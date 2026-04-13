from datetime import datetime

from app.schemas.base import ApiSchema


class ValidationErrorItem(ApiSchema):
    field: str
    message: str
    errorType: str


class ApiErrorResponse(ApiSchema):
    error: str
    details: str
    status: int
    source: str
    upstreamPath: str
    upstreamStatus: int | None
    recoveryHint: str
    requestId: str
    timestamp: datetime
    environment: str
    validationErrors: list[ValidationErrorItem] | None = None
