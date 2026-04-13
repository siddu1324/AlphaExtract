from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.bootstrap import create_service_container
from app.core.config import get_settings
from app.core.error_handling import (
    install_exception_handlers,
    install_request_context_middleware,
)
from app.core.observability import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.state.settings = settings
    install_request_context_middleware(application, settings)
    install_exception_handlers(application, settings)
    application.state.container = create_service_container()
    application.include_router(api_router, prefix="/api")

    return application


app = create_app()
