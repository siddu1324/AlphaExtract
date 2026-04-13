from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_auth_service
from app.schemas.auth import AuthMeResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me", response_model=AuthMeResponse)
def read_current_user(
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> AuthMeResponse:
    return auth_service.get_current_session()
