from __future__ import annotations

from fastapi import FastAPI

from app.api.exception_handlers import register_exception_handlers
from app.api.middleware import RequestLogMiddleware
from app.api.routes.documents import router as documents_router
from app.api.routes.health import router as health_router
from app.container import Container
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.models import Base


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, debug=settings.debug)
    app.add_middleware(RequestLogMiddleware)

    container = Container()
    app.container = container

    register_exception_handlers(app)
    app.include_router(health_router)
    app.include_router(documents_router)

    @app.on_event("startup")
    def on_startup() -> None:
        engine = app.container.engine()
        Base.metadata.create_all(bind=engine)

    return app


app = create_app()
