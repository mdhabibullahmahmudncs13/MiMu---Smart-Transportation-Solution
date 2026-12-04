from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.core.exceptions import AppException, app_exception_handler
from app.routers import (
    auth,
    profile,
    admin,
    vehicles,
    rides,
    jobs,
    quotes,
    bookings,
    payments,
    ratings,
    notifications,
)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        description="Unified REST API for MiMu rides, rentals, payments, and admin verification.",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # Global Exception Handlers
    app.add_exception_handler(AppException, app_exception_handler)

    # CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register Routers
    app.include_router(auth.router)
    app.include_router(profile.router)
    app.include_router(admin.router)
    app.include_router(vehicles.router)
    app.include_router(rides.router)
    app.include_router(jobs.router)
    app.include_router(quotes.router)
    app.include_router(bookings.router)
    app.include_router(payments.router)
    app.include_router(ratings.router)
    app.include_router(notifications.router)

    @app.get("/api/v1/health", tags=["Health"])
    def health_check(db: Session = Depends(get_db)):
        """Check system and database connectivity status."""
        try:
            db.execute(text("SELECT 1"))
            db_status = "connected"
        except Exception as e:
            db_status = f"disconnected: {str(e)}"

        return {
            "status": "healthy" if db_status == "connected" else "degraded",
            "app": settings.APP_NAME,
            "environment": settings.APP_ENV,
            "database": db_status,
        }

    return app


app = create_app()
