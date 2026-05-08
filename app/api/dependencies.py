from __future__ import annotations

from collections.abc import Generator

from fastapi import Request
from sqlalchemy.orm import Session

from app.services.extraction_service import ExtractionService


def get_db_session(request: Request) -> Generator[Session, None, None]:
    session_factory = request.app.container.session_factory()
    session: Session = session_factory()
    try:
        yield session
    finally:
        session.close()


def get_extraction_service(request: Request) -> ExtractionService:
    return request.app.container.extraction_service()
