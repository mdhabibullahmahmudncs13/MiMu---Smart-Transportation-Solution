from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Vehicle, UserRole, VehicleStatus
from app.schemas import VehicleCreateRequest, VehicleUpdateRequest, VehicleResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/v1/vehicles", tags=["Vehicles"])


@router.post("", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def register_vehicle(
    req: VehicleCreateRequest,
    current_user: User = Depends(require_role(UserRole.DRIVER, UserRole.OWNER)),
    db: Session = Depends(get_db),
):
    """Register a new vehicle under the authenticated driver or owner."""
    # Check if plate_no is already taken
    existing = db.query(Vehicle).filter(Vehicle.plate_no == req.plate_no).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Vehicle with plate number '{req.plate_no}' is already registered",
        )

    # For bike/car, default capacity if not provided
    capacity = req.capacity
    if capacity is None:
        if req.type == "bike":
            capacity = 1
        elif req.type == "car":
            capacity = 4

    vehicle = Vehicle(
        owner_id=current_user.id,
        type=req.type,
        plate_no=req.plate_no.strip().upper(),
        capacity=capacity,
        status=VehicleStatus.PENDING,
    )
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.get("", response_model=List[VehicleResponse])
def get_my_vehicles(
    current_user: User = Depends(require_role(UserRole.DRIVER, UserRole.OWNER, UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    """List all vehicles owned by the authenticated driver or owner (or all if admin)."""
    if current_user.role == UserRole.ADMIN:
        return db.query(Vehicle).all()
    return db.query(Vehicle).filter(Vehicle.owner_id == current_user.id).all()


@router.get("/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle_details(
    vehicle_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve details for a specific vehicle."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")

    # Only owner or admin can view inactive/pending details
    if vehicle.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        if vehicle.status != VehicleStatus.APPROVED:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    return vehicle


@router.put("/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(
    vehicle_id: int,
    req: VehicleUpdateRequest,
    current_user: User = Depends(require_role(UserRole.DRIVER, UserRole.OWNER)),
    db: Session = Depends(get_db),
):
    """Update vehicle capacity or toggle inactive state."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id, Vehicle.owner_id == current_user.id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found or not owned by you")

    if req.capacity is not None:
        vehicle.capacity = req.capacity

    if req.status is not None:
        # Non-admins can only toggle between approved and inactive if already approved
        if req.status == VehicleStatus.INACTIVE and vehicle.status == VehicleStatus.APPROVED:
            vehicle.status = VehicleStatus.INACTIVE
        elif req.status == VehicleStatus.APPROVED and vehicle.status == VehicleStatus.INACTIVE:
            vehicle.status = VehicleStatus.APPROVED
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot manually approve or set status without admin verification",
            )

    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle
