from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.config import settings
from app.models import User, DriverProfile, UserRole, VerificationStatus
from app.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    GoogleAuthRequest,
    GoogleAuthResponse,
    TokenResponse,
    TokenRefreshRequest,
    AccessTokenResponse,
    UserResponse,
)
from app.core.security import hash_password, verify_password, create_token, decode_token

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(req: UserRegisterRequest, db: Session = Depends(get_db)):
    """Register a new user with their chosen role and optional driver profile."""
    # Check if email or phone already registered
    existing_user = db.query(User).filter((User.email == req.email) | (User.phone == req.phone)).first()
    if existing_user:
        if existing_user.email == req.email:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone number is already registered")

    # If registering as driver, ensure license_no is supplied
    if req.role == UserRole.DRIVER and not req.license_no:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="license_no is required when registering with role 'driver'",
        )

    # Create new User
    user = User(
        name=req.name,
        phone=req.phone,
        email=req.email,
        password_hash=hash_password(req.password),
        role=req.role,
        is_active=True,
    )
    db.add(user)
    db.flush()  # Populates user.id before commit

    # Create DriverProfile if driver
    if req.role == UserRole.DRIVER:
        driver_profile = DriverProfile(
            user_id=user.id,
            license_no=req.license_no,
            status=VerificationStatus.PENDING,
            is_online=False,
        )
        db.add(driver_profile)

    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(req: UserLoginRequest, db: Session = Depends(get_db)):
    """Authenticate user with email and password, issuing access & refresh JWTs."""
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.password_hash or ""):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    token_payload = {"sub": str(user.id), "role": user.role.value}
    access_token = create_token(token_payload, token_type="access")
    refresh_token = create_token(token_payload, token_type="refresh")

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=AccessTokenResponse)
def refresh_token(req: TokenRefreshRequest, db: Session = Depends(get_db)):
    """Exchange a valid refresh token for a newly issued access token."""
    payload = decode_token(req.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    user = db.query(User).filter(User.id == int(user_id_str)).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")

    new_access_token = create_token(
        {"sub": str(user.id), "role": user.role.value},
        token_type="access",
    )

    return AccessTokenResponse(
        access_token=new_access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/google", response_model=GoogleAuthResponse)
def google_auth(req: GoogleAuthRequest, db: Session = Depends(get_db)):
    """Authenticate or register a user via Google Sign-In.

    Accepts either:
    - A Google ID token (web / GSI button) verified via tokeninfo endpoint
    - A Google OAuth access token (mobile / Flet) verified via userinfo endpoint
    """
    import httpx

    if not req.id_token and not req.access_token:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide either id_token or access_token",
        )

    # ----- Step 1: Verify token with Google -----
    google_payload: dict = {}
    try:
        if req.id_token:
            # Verify ID token via tokeninfo
            resp = httpx.get(
                "https://oauth2.googleapis.com/tokeninfo",
                params={"id_token": req.id_token},
                timeout=10.0,
            )
            if resp.status_code != 200:
                raise ValueError("ID token verification failed")
            google_payload = resp.json()

            # Validate audience matches our client ID
            if settings.GOOGLE_CLIENT_ID:
                aud = google_payload.get("aud", "")
                if aud != settings.GOOGLE_CLIENT_ID:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Token audience mismatch",
                    )
        else:
            # Verify access token via userinfo (mobile / Flet OAuth flow)
            resp = httpx.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {req.access_token}"},
                timeout=10.0,
            )
            if resp.status_code != 200:
                raise ValueError("Access token verification failed")
            google_payload = resp.json()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google token",
        )

    google_sub = google_payload.get("sub")
    email = google_payload.get("email")
    email_verified = google_payload.get("email_verified", False)
    name = google_payload.get("name", "")
    picture = google_payload.get("picture", "")

    if not google_sub or not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google token missing required claims",
        )

    # email_verified can be bool (userinfo) or string "true" (tokeninfo)
    if str(email_verified).lower() not in ("true", "1"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Google email not verified",
        )

    # ----- Step 2: Find or create user -----
    is_new_user = False

    # Try by google_id first, then by email
    user = db.query(User).filter(User.google_id == google_sub).first()
    if not user:
        user = db.query(User).filter(User.email == email).first()
        if user:
            # Link existing email-based account to Google
            user.google_id = google_sub
            if picture and not user.avatar_url:
                user.avatar_url = picture
        else:
            # Create brand-new user
            if req.role == UserRole.ADMIN:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Cannot self-register as admin",
                )
            is_new_user = True
            user_role = req.role or UserRole.RIDER
            user = User(
                name=name or email.split("@")[0],
                phone=None,
                email=email,
                password_hash=None,
                role=user_role,
                google_id=google_sub,
                avatar_url=picture or None,
                is_active=True,
            )
            db.add(user)
            if user_role == UserRole.DRIVER:
                db.flush()
                db.add(
                    DriverProfile(
                        user_id=user.id,
                        license_no="PENDING",
                        status=VerificationStatus.PENDING,
                        is_online=False,
                    )
                )

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    db.commit()
    db.refresh(user)

    # ----- Step 3: Issue JWT tokens -----
    token_payload = {"sub": str(user.id), "role": user.role.value}
    access_token = create_token(token_payload, token_type="access")
    refresh_token = create_token(token_payload, token_type="refresh")

    return GoogleAuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        is_new_user=is_new_user,
        user=user,
    )


@router.get("/google/client-id")
def get_google_client_id():
    """Return the Google client ID for frontend use (public, non-sensitive)."""
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Google Sign-In not configured",
        )
    return {"client_id": settings.GOOGLE_CLIENT_ID}
