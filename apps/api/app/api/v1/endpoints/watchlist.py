from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.errors import conflict_error, not_found_error
from app.dependencies import get_watchlist_service
from app.schemas.watchlist import (
    WatchlistCreateRequest,
    WatchlistEntry,
    WatchlistResponse,
    WatchlistUpdateRequest,
)
from app.services.errors import ResourceConflictError, ResourceNotFoundError
from app.services.watchlist_service import WatchlistService

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


@router.get("", response_model=WatchlistResponse)
def list_watchlist(
    watchlist_service: Annotated[WatchlistService, Depends(get_watchlist_service)],
) -> WatchlistResponse:
    return WatchlistResponse(watchlist=watchlist_service.list_watchlist())


@router.post("", response_model=WatchlistEntry, status_code=status.HTTP_201_CREATED)
def create_watchlist_entry(
    request: WatchlistCreateRequest,
    watchlist_service: Annotated[WatchlistService, Depends(get_watchlist_service)],
) -> WatchlistEntry:
    try:
        return watchlist_service.create_entry(request)
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
    except ResourceConflictError as error:
        raise conflict_error(str(error)) from error


@router.patch("/{company_id}", response_model=WatchlistEntry)
def update_watchlist_entry(
    company_id: str,
    request: WatchlistUpdateRequest,
    watchlist_service: Annotated[WatchlistService, Depends(get_watchlist_service)],
) -> WatchlistEntry:
    try:
        return watchlist_service.update_entry(company_id, request)
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist_entry(
    company_id: str,
    watchlist_service: Annotated[WatchlistService, Depends(get_watchlist_service)],
) -> Response:
    try:
        watchlist_service.delete_entry(company_id)
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error

    return Response(status_code=status.HTTP_204_NO_CONTENT)
