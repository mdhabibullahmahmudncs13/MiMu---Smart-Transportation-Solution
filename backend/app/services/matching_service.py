from typing import Optional, Tuple
from sqlalchemy.orm import Session
from app.models import DriverProfile, User, Vehicle, VehicleStatus, VerificationStatus, VehicleType
from app.utils.geo import haversine_km

MAX_SEARCH_RADIUS_KM = 10.0


def find_nearest_driver(
    db: Session,
    pickup_lat: float,
    pickup_lng: float,
    vehicle_type: VehicleType,
    max_radius_km: float = MAX_SEARCH_RADIUS_KM,
) -> Optional[Tuple[User, Vehicle, float]]:
    """
    Find the closest online and approved driver who possesses an approved vehicle
    of the matching vehicle type (e.g. bike or car).
    Returns (DriverUser, ApprovedVehicle, distance_km) or None.
    """
    # 1. Query online, approved drivers who have posted coordinates
    candidate_profiles = (
        db.query(DriverProfile)
        .join(User, DriverProfile.user_id == User.id)
        .filter(
            DriverProfile.is_online == True,
            DriverProfile.status == VerificationStatus.APPROVED,
            DriverProfile.last_lat.isnot(None),
            DriverProfile.last_lng.isnot(None),
            User.is_active == True,
        )
        .all()
    )

    best_match = None
    min_distance = float("inf")

    for profile in candidate_profiles:
        # Check if driver has an approved vehicle matching the ride's vehicle_type
        vehicle = (
            db.query(Vehicle)
            .filter(
                Vehicle.owner_id == profile.user_id,
                Vehicle.type == vehicle_type,
                Vehicle.status == VehicleStatus.APPROVED,
            )
            .first()
        )
        if not vehicle:
            continue

        distance = haversine_km(
            pickup_lat,
            pickup_lng,
            float(profile.last_lat),
            float(profile.last_lng),
        )

        if distance <= max_radius_km and distance < min_distance:
            min_distance = distance
            best_match = (profile.user, vehicle, distance)

    return best_match
