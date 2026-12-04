from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    User,
    Ride,
    RideLocation,
    Vehicle,
    DriverProfile,
    UserRole,
    RideStatus,
    VehicleType,
)
from app.schemas import (
    RideCreateRequest,
    RideResponse,
    RideDriverInfo,
    RideLocationBreadcrumb,
    DriverLocationUpdate,
)
from app.core.dependencies import get_current_user, require_role
from app.services.matching_service import find_nearest_driver
from app.utils.geo import haversine_km

router = APIRouter(prefix="/api/v1/rides", tags=["Rides"])


def serialize_ride_response(ride: Ride, db: Session) -> RideResponse:
    """Helper to assemble ride details, driver profile info, and latest tracking point."""
    driver_info = None
    if ride.driver_id:
        driver_user = db.query(User).filter(User.id == ride.driver_id).first()
        driver_profile = db.query(DriverProfile).filter(DriverProfile.user_id == ride.driver_id).first()
        vehicle = db.query(Vehicle).filter(Vehicle.id == ride.vehicle_id).first() if ride.vehicle_id else None

        if driver_user and driver_profile:
            driver_info = RideDriverInfo(
                id=driver_user.id,
                name=driver_user.name,
                phone=driver_user.phone,
                vehicle_plate=vehicle.plate_no if vehicle else None,
                last_lat=float(driver_profile.last_lat) if driver_profile.last_lat else None,
                last_lng=float(driver_profile.last_lng) if driver_profile.last_lng else None,
            )

    # Latest breadcrumb
    latest_loc = (
        db.query(RideLocation)
        .filter(RideLocation.ride_id == ride.id)
        .order_by(RideLocation.recorded_at.desc())
        .first()
    )
    last_location = (
        RideLocationBreadcrumb(
            lat=float(latest_loc.lat),
            lng=float(latest_loc.lng),
            recorded_at=latest_loc.recorded_at,
        )
        if latest_loc
        else None
    )

    return RideResponse(
        id=ride.id,
        rider_id=ride.rider_id,
        driver_id=ride.driver_id,
        vehicle_id=ride.vehicle_id,
        pickup_lat=float(ride.pickup_lat),
        pickup_lng=float(ride.pickup_lng),
        pickup_label=ride.pickup_label,
        dest_lat=float(ride.dest_lat),
        dest_lng=float(ride.dest_lng),
        dest_label=ride.dest_label,
        vehicle_type=ride.vehicle_type,
        fare=float(ride.fare) if ride.fare else None,
        status=ride.status,
        created_at=ride.created_at,
        updated_at=ride.updated_at,
        driver=driver_info,
        last_location=last_location,
    )


@router.post("", response_model=RideResponse, status_code=status.HTTP_201_CREATED)
def request_ride(
    req: RideCreateRequest,
    current_user: User = Depends(require_role(UserRole.RIDER)),
    db: Session = Depends(get_db),
):
    """Rider creates a new bike or car ride request and triggers driver matching."""
    if req.vehicle_type not in [VehicleType.BIKE, VehicleType.CAR]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rides are only available for 'bike' or 'car'",
        )

    # Check if rider already has an active ride
    active_ride = (
        db.query(Ride)
        .filter(
            Ride.rider_id == current_user.id,
            Ride.status.in_([RideStatus.REQUESTED, RideStatus.ACCEPTED, RideStatus.IN_PROGRESS]),
        )
        .first()
    )
    if active_ride:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active ride request in progress",
        )

    ride = Ride(
        rider_id=current_user.id,
        vehicle_type=req.vehicle_type,
        pickup_lat=Decimal(str(req.pickup_lat)),
        pickup_lng=Decimal(str(req.pickup_lng)),
        pickup_label=req.pickup_label,
        dest_lat=Decimal(str(req.dest_lat)),
        dest_lng=Decimal(str(req.dest_lng)),
        dest_label=req.dest_label,
        status=RideStatus.REQUESTED,
    )
    db.add(ride)
    db.commit()
    db.refresh(ride)

    # Auto-matching attempt
    match = find_nearest_driver(db, req.pickup_lat, req.pickup_lng, req.vehicle_type)
    if match:
        driver_user, vehicle, _ = match
        ride.driver_id = driver_user.id
        ride.vehicle_id = vehicle.id
        db.add(ride)
        db.commit()
        db.refresh(ride)

    return serialize_ride_response(ride, db)


@router.get("/{ride_id}", response_model=RideResponse)
def get_ride(
    ride_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Poll ride status, driver details, and latest location breadcrumb."""
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found")

    # Access control: rider, assigned driver, or admin
    if current_user.role != UserRole.ADMIN:
        if current_user.id not in [ride.rider_id, ride.driver_id]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    return serialize_ride_response(ride, db)


@router.post("/{ride_id}/accept", response_model=RideResponse)
def accept_ride(
    ride_id: int,
    current_user: User = Depends(require_role(UserRole.DRIVER)),
    db: Session = Depends(get_db),
):
    """Driver accepts an incoming ride request."""
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found")

    if ride.status != RideStatus.REQUESTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot accept ride in status '{ride.status.value}'",
        )

    # If already targeted to another driver
    if ride.driver_id and ride.driver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ride has already been assigned to another driver",
        )

    # Verify driver has an approved vehicle matching ride's vehicle_type
    vehicle = (
        db.query(Vehicle)
        .filter(
            Vehicle.owner_id == current_user.id,
            Vehicle.type == ride.vehicle_type,
            Vehicle.status == "approved",
        )
        .first()
    )
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Driver does not possess an approved vehicle of type '{ride.vehicle_type.value}'",
        )

    ride.driver_id = current_user.id
    ride.vehicle_id = vehicle.id
    ride.status = RideStatus.ACCEPTED
    db.add(ride)
    db.commit()
    db.refresh(ride)
    return serialize_ride_response(ride, db)


@router.post("/{ride_id}/start", response_model=RideResponse)
def start_ride(
    ride_id: int,
    current_user: User = Depends(require_role(UserRole.DRIVER)),
    db: Session = Depends(get_db),
):
    """Driver marks ride as started after picking up the rider."""
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride or ride.driver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found or not assigned to you")

    if ride.status != RideStatus.ACCEPTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ride must be in 'accepted' status to start (current: {ride.status.value})",
        )

    ride.status = RideStatus.IN_PROGRESS
    db.add(ride)
    db.commit()
    db.refresh(ride)
    return serialize_ride_response(ride, db)


@router.post("/{ride_id}/location")
def post_ride_location(
    ride_id: int,
    req: DriverLocationUpdate,
    current_user: User = Depends(require_role(UserRole.DRIVER)),
    db: Session = Depends(get_db),
):
    """Driver posts GPS coordinate update during active ride (every 3-5 seconds)."""
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride or ride.driver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found or not assigned to you")

    if ride.status not in [RideStatus.ACCEPTED, RideStatus.IN_PROGRESS]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ride is no longer active")

    # 1. Record breadcrumb in ride_locations
    breadcrumb = RideLocation(
        ride_id=ride.id,
        lat=Decimal(str(req.lat)),
        lng=Decimal(str(req.lng)),
        recorded_at=datetime.utcnow(),
    )
    db.add(breadcrumb)

    # 2. Update driver's last known position
    driver_profile = db.query(DriverProfile).filter(DriverProfile.user_id == current_user.id).first()
    if driver_profile:
        driver_profile.last_lat = Decimal(str(req.lat))
        driver_profile.last_lng = Decimal(str(req.lng))
        db.add(driver_profile)

    db.commit()
    return {"recorded": True, "recorded_at": breadcrumb.recorded_at}


@router.post("/{ride_id}/complete", response_model=RideResponse)
def complete_ride(
    ride_id: int,
    current_user: User = Depends(require_role(UserRole.DRIVER)),
    db: Session = Depends(get_db),
):
    """Driver completes ride; fare is calculated based on trip distance."""
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride or ride.driver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found or not assigned to you")

    if ride.status != RideStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ride must be in 'in_progress' status to complete (current: {ride.status.value})",
        )

    # Calculate trip distance and fare
    trip_distance_km = haversine_km(
        float(ride.pickup_lat),
        float(ride.pickup_lng),
        float(ride.dest_lat),
        float(ride.dest_lng),
    )
    # Simple fare formula: Base fare + per km rate
    base_fare = 30.0 if ride.vehicle_type == VehicleType.BIKE else 60.0
    per_km = 15.0 if ride.vehicle_type == VehicleType.BIKE else 30.0
    calculated_fare = base_fare + (trip_distance_km * per_km)

    ride.fare = Decimal(str(round(calculated_fare, 2)))
    ride.status = RideStatus.COMPLETED
    db.add(ride)
    db.commit()
    db.refresh(ride)
    return serialize_ride_response(ride, db)


@router.post("/{ride_id}/cancel", response_model=RideResponse)
def cancel_ride(
    ride_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Rider or driver cancels the ride before it starts."""
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found")

    if current_user.id not in [ride.rider_id, ride.driver_id] and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    if ride.status in [RideStatus.COMPLETED, RideStatus.CANCELLED]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ride is already finished")

    ride.status = RideStatus.CANCELLED
    db.add(ride)
    db.commit()
    db.refresh(ride)
    return serialize_ride_response(ride, db)
