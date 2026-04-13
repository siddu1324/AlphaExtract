from __future__ import annotations

from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import Settings
from app.core.observability import api_logger
from app.schemas.errors import ApiErrorResponse, ValidationErrorItem

DEFAULT_RECOVERY_HINTS = {
    404: "Verify the requested resource exists and has been seeded in the current environment.",
    409: "Refresh the current state before retrying the mutation.",
    422: "Correct the request payload to match the API schema before retrying.",
    503: "Verify the required provider configuration and local services before retrying.",
    500: "Check backend logs and request metadata before retrying.",
}

DEFAULT_ERROR_LABELS = {
    404: "Resource not found",
    409: "Conflict detected",
    422: "Request validation failed",
    503: "Provider unavailable",
    500: "Internal server error",
}


def install_request_context_middleware(application: FastAPI, settings: Settings) -> None:
    @application.middleware("http")
    async def add_request_context(request: Request, call_next) -> Response:
        request_id = uuid4().hex
        request.state.request_id = request_id
        started_at = perf_counter()

        response = await call_next(request)

        duration_ms = round((perf_counter() - started_at) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        api_logger.info(
            "request.completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
                "service": settings.app_name,
                "environment": settings.app_env,
            },
        )
        return response


def install_exception_handlers(application: FastAPI, settings: Settings) -> None:
    @application.exception_handler(HTTPException)
    async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
        return build_error_response(
            request=request,
            settings=settings,
            status_code=exc.status_code,
            details=coerce_error_details(exc.detail),
        )

    @application.exception_handler(StarletteHTTPException)
    async def handle_starlette_http_exception(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        return build_error_response(
            request=request,
            settings=settings,
            status_code=exc.status_code,
            details=coerce_error_details(exc.detail),
        )

    @application.exception_handler(RequestValidationError)
    async def handle_validation_exception(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        validation_errors = [
            ValidationErrorItem(
                field=".".join(str(part) for part in item["loc"]),
                message=item["msg"],
                errorType=item["type"],
            )
            for item in exc.errors()
        ]
        return build_error_response(
            request=request,
            settings=settings,
            status_code=422,
            details="Request payload did not satisfy the API contract.",
            validation_errors=validation_errors,
        )

    @application.exception_handler(Exception)
    async def handle_unexpected_exception(request: Request, exc: Exception) -> JSONResponse:
        api_logger.exception(
            "request.unhandled_exception",
            extra={
                "request_id": get_request_id(request),
                "method": request.method,
                "path": request.url.path,
                "service": settings.app_name,
                "environment": settings.app_env,
                "exception_type": exc.__class__.__name__,
            },
        )
        return build_error_response(
            request=request,
            settings=settings,
            status_code=500,
            details="The backend hit an unexpected error while processing the request.",
        )


def build_error_response(
    *,
    request: Request,
    settings: Settings,
    status_code: int,
    details: str,
    validation_errors: list[ValidationErrorItem] | None = None,
) -> JSONResponse:
    payload = ApiErrorResponse(
        error=DEFAULT_ERROR_LABELS.get(status_code, "Request failed"),
        details=details,
        status=status_code,
        source=settings.app_name,
        upstreamPath=request.url.path,
        upstreamStatus=status_code,
        recoveryHint=DEFAULT_RECOVERY_HINTS.get(
            status_code,
            "Review the request metadata and backend logs before retrying.",
        ),
        requestId=get_request_id(request),
        timestamp=datetime.now(UTC),
        environment=settings.app_env,
        validationErrors=validation_errors,
    )
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(mode="json"),
        headers={"X-Request-ID": payload.requestId},
    )


def coerce_error_details(detail: object) -> str:
    if isinstance(detail, str):
        return detail
    return str(detail)


def get_request_id(request: Request) -> str:
    request_id = getattr(request.state, "request_id", None)
    if isinstance(request_id, str) and request_id:
        return request_id
    generated = uuid4().hex
    request.state.request_id = generated
    return generated
