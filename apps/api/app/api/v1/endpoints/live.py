from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.errors import not_found_error
from app.dependencies import get_live_console_service
from app.schemas.live import LiveConsoleResponse
from app.services.errors import ResourceNotFoundError
from app.services.live_console_service import LiveConsoleService

router = APIRouter(prefix="/live", tags=["live"])


@router.get("/{company_id}", response_model=LiveConsoleResponse)
def get_live_console(
    company_id: str,
    live_console_service: Annotated[
        LiveConsoleService,
        Depends(get_live_console_service),
    ],
) -> LiveConsoleResponse:
    try:
        return live_console_service.get_live_console(company_id)
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
