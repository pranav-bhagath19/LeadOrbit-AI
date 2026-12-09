"""LeadOrbit AI FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging, logger
from app.database.session import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging(settings.log_level)
    if settings.secret_key == "dev-secret-change-in-production":
        logger.warning("Using default SECRET_KEY. Change it before production deployment.")
    # NOTE: Schema migrations are managed by Alembic. We do not call
    # Base.metadata.create_all here so migrations remain the source of truth.
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="LeadOrbit AI",
        description="Discover. Qualify. Engage.",
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api/v1")

    @app.get("/api/health", tags=["health"])
    async def health():
        return {"status": "ok", "service": "leadorbit-ai", "version": settings.app_version}

    return app


app = create_app()
