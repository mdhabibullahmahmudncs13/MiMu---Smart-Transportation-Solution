from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, RentalJob, Quote, UserRole, JobStatus, VehicleType
from app.schemas import JobCreateRequest, JobResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/v1/jobs", tags=["Rental Jobs"])


def serialize_job(job: RentalJob, db: Session) -> JobResponse:
    quote_count = db.query(Quote).filter(Quote.job_id == job.id).count()
    return JobResponse(
        id=job.id,
        business_id=job.business_id,
        vehicle_type=job.vehicle_type,
        route_or_site=job.route_or_site,
        start_date=job.start_date,
        details=job.details,
        status=job.status,
        created_at=job.created_at,
        quote_count=quote_count,
    )


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def post_rental_job(
    req: JobCreateRequest,
    current_user: User = Depends(require_role(UserRole.BUSINESS)),
    db: Session = Depends(get_db),
):
    """Business user posts a heavy vehicle rental job (bus, truck, industrial)."""
    if req.vehicle_type not in [VehicleType.BUS, VehicleType.TRUCK, VehicleType.INDUSTRIAL]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rental jobs only support heavy vehicles: 'bus', 'truck', or 'industrial'",
        )

    job = RentalJob(
        business_id=current_user.id,
        vehicle_type=req.vehicle_type,
        route_or_site=req.route_or_site,
        start_date=req.start_date,
        details=req.details,
        status=JobStatus.OPEN,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return serialize_job(job, db)


@router.get("", response_model=List[JobResponse])
def list_rental_jobs(
    status_filter: Optional[JobStatus] = None,
    vehicle_type: Optional[VehicleType] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List rental jobs.
    - Business sees all their own jobs.
    - Vehicle Owners & Admins see open/quoted jobs to send quotes.
    """
    query = db.query(RentalJob)

    if current_user.role == UserRole.BUSINESS:
        query = query.filter(RentalJob.business_id == current_user.id)
    else:
        # Default for owners/drivers is viewing open jobs
        if not status_filter:
            query = query.filter(RentalJob.status.in_([JobStatus.OPEN, JobStatus.QUOTED]))

    if status_filter:
        query = query.filter(RentalJob.status == status_filter)

    if vehicle_type:
        query = query.filter(RentalJob.vehicle_type == vehicle_type)

    jobs = query.order_by(RentalJob.created_at.desc()).all()
    return [serialize_job(j, db) for j in jobs]


@router.get("/{job_id}", response_model=JobResponse)
def get_job_detail(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve details for a specific rental job."""
    job = db.query(RentalJob).filter(RentalJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rental job not found")
    return serialize_job(job, db)
