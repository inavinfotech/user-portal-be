from typing import Any, Dict

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api import deps
from app.core.config import settings
from app.db.session import get_db
from app.shared.settings_store import get_settings_map_sync, upsert_settings_map_sync

router = APIRouter()

DEFAULT_USER_SETTINGS: Dict[str, Any] = {
    "session_ttl_minutes": settings.ACCESS_TOKEN_EXPIRE_MINUTES,
    "password_min_length": 8,
    "allow_self_registration": False,
    "enforce_single_session": False,
    "default_role": "user",
}


class UserSettingsUpdate(BaseModel):
    session_ttl_minutes: int | None = None
    password_min_length: int | None = None
    allow_self_registration: bool | None = None
    enforce_single_session: bool | None = None
    default_role: str | None = None


@router.get("/", response_model=Dict[str, Any])
def read_system_settings(
    db: Session = Depends(get_db),
    _admin=Depends(deps.RoleChecker(["admin"])),
):
    return get_settings_map_sync(db, DEFAULT_USER_SETTINGS)


@router.put("/", response_model=Dict[str, Any])
def update_system_settings(
    payload: UserSettingsUpdate,
    db: Session = Depends(get_db),
    _admin=Depends(deps.RoleChecker(["admin"])),
):
    updates = payload.model_dump(exclude_none=True)
    return upsert_settings_map_sync(db, updates, DEFAULT_USER_SETTINGS)

