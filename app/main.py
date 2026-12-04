from fastapi import FastAPI
from sqlalchemy import text
from app.core.config import settings
from app.api.v1.endpoints import (
    users,
    auth,
    rbac,
    applications,
    external,
    sessions,
    dashboard,
    addresses,
    settings as settings_router,
)
from app.db.session import engine, Base
from app.models import user, auth as auth_models, session, application  # Import all models
from app.shared.middleware import apply_standard_middleware, create_health_router

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Create database tables
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

apply_standard_middleware(app, cors_origins=settings.ALLOWED_ORIGINS, rate_limit_rpm=400)


def _db_ready() -> bool:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True


app.include_router(create_health_router("portal-user", _db_ready))

# API Routes
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(rbac.router, prefix=f"{settings.API_V1_STR}/rbac", tags=["rbac"])
app.include_router(applications.router, prefix=f"{settings.API_V1_STR}/applications", tags=["applications"])
app.include_router(external.router, prefix=f"{settings.API_V1_STR}/external", tags=["external"])
app.include_router(sessions.router, prefix=f"{settings.API_V1_STR}/sessions", tags=["sessions"])
app.include_router(dashboard.router, prefix=f"{settings.API_V1_STR}/dashboard", tags=["dashboard"])
app.include_router(users.router, prefix=f"{settings.API_V1_STR}/users", tags=["users"])
app.include_router(addresses.router, prefix=f"{settings.API_V1_STR}/addresses", tags=["addresses"])
app.include_router(settings_router.router, prefix=f"{settings.API_V1_STR}/settings", tags=["settings"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
