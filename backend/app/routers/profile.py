import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, DriverProfile, Document, Vehicle, UserRole, VerificationStatus
from app.schemas import (
    UserResponse,
    UserProfileUpdate,
    DocumentResponse,
    DriverStatusResponse,
    DriverLocationUpdate,
)
from app.core.dependencies import get_current_user, require_role
from app.utils.file_utils import save_upload_file

router = APIRouter(prefix="/api/v1/me", tags=["Profile & Documents"])


@router.get("", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):
    """Retrieve the authenticated user's current profile."""
    return current_user


@router.put("", response_model=UserResponse)
def update_my_profile(
    req: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update authenticated user's name or phone."""
    if req.name is not None:
        current_user.name = req.name

    if req.phone is not None:
        existing = db.query(User).filter(User.phone == req.phone, User.id != current_user.id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone number is already in use")
        current_user.phone = req.phone

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def upload_document(
    doc_type: str = Form(..., min_length=2, max_length=60),
    vehicle_id: Optional[int] = Form(None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload identity or vehicle documents (NID, driving license, registration)."""
    if vehicle_id:
        vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id, Vehicle.owner_id == current_user.id).first()
        if not vehicle:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found or not owned by you")

    saved_path = save_upload_file(file, user_id=current_user.id, doc_type=doc_type)

    doc = Document(
        user_id=current_user.id,
        vehicle_id=vehicle_id,
        doc_type=doc_type,
        file_url=saved_path,
        status=VerificationStatus.PENDING,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/documents", response_model=List[DocumentResponse])
def get_my_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all documents uploaded by the authenticated user."""
    return db.query(Document).filter(Document.user_id == current_user.id).all()


@router.get("/documents/{doc_id}/file")
def stream_document_file(
    doc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Securely stream document file to owner or admin."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    if doc.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    if not os.path.exists(doc.file_url):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File missing on disk")

    return FileResponse(path=doc.file_url, filename=os.path.basename(doc.file_url))


# -----------------------------------------------------------------------------
# Driver Status & Location Management
# -----------------------------------------------------------------------------
@router.get("/driver/status", response_model=DriverStatusResponse)
def get_driver_status(
    current_user: User = Depends(require_role(UserRole.DRIVER)),
    db: Session = Depends(get_db),
):
    """Get the driver's online status, verification state, and last location."""
    profile = db.query(DriverProfile).filter(DriverProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver profile not found")
    return profile


@router.post("/driver/toggle-online", response_model=DriverStatusResponse)
def toggle_driver_online(
    current_user: User = Depends(require_role(UserRole.DRIVER)),
    db: Session = Depends(get_db),
):
    """Toggle online/offline. Driver must be verified (approved) by admin to go online."""
    profile = db.query(DriverProfile).filter(DriverProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver profile not found")

    # If currently offline and attempting to go online: verify status
    if not profile.is_online:
        if profile.status != VerificationStatus.APPROVED:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot go online until your driver documents have been approved by an admin.",
            )
        profile.is_online = True
    else:
        profile.is_online = False

    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/driver/location", response_model=DriverStatusResponse)
def update_driver_location(
    req: DriverLocationUpdate,
    current_user: User = Depends(require_role(UserRole.DRIVER)),
    db: Session = Depends(get_db),
):
    """Update driver's current coordinates."""
    profile = db.query(DriverProfile).filter(DriverProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver profile not found")

    profile.last_lat = req.lat
    profile.last_lng = req.lng
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile
