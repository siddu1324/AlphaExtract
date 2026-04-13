from datetime import datetime
from enum import StrEnum

from app.schemas.base import ApiSchema


class AuthProvider(StrEnum):
    MOCK_FIREBASE = "mock-firebase"


class AuthRole(StrEnum):
    ANALYST = "analyst"
    ADMIN = "admin"


class AuthUser(ApiSchema):
    uid: str
    email: str
    display_name: str
    role: AuthRole


class AuthSession(ApiSchema):
    provider: AuthProvider
    issued_at: datetime
    expires_at: datetime
    user: AuthUser


class AuthMeResponse(ApiSchema):
    session: AuthSession
