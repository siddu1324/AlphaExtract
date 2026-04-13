from fastapi import HTTPException


def not_found_error(details: str) -> HTTPException:
    return HTTPException(status_code=404, detail=details)


def conflict_error(details: str) -> HTTPException:
    return HTTPException(status_code=409, detail=details)


def provider_unavailable_error(details: str) -> HTTPException:
    return HTTPException(status_code=503, detail=details)
