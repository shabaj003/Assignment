from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.db.models import Document, ExtractionResult
from app.domain.enums import DocumentType, ProcessingStatus


class DocumentRepository:
    def create_document(
        self,
        *,
        session: Session,
        file_name: str,
        file_path: str,
        document_type: DocumentType,
    ) -> Document:
        document = Document(
            file_name=file_name,
            file_path=file_path,
            document_type=document_type.value,
            status=ProcessingStatus.PROCESSING.value,
        )
        session.add(document)
        session.flush()
        return document

    def get_by_id(self, *, session: Session, document_id: str) -> Document | None:
        return session.get(Document, document_id)

    def mark_completed(
        self,
        *,
        session: Session,
        document: Document,
        raw_text: str,
        extracted_data: dict[str, Any],
        requested_fields: list[str],
    ) -> Document:
        document.status = ProcessingStatus.COMPLETED.value
        document.raw_text = raw_text
        document.error_message = None
        document.updated_at = datetime.now(timezone.utc)

        if document.extraction_result is None:
            document.extraction_result = ExtractionResult(
                extracted_data=extracted_data,
                requested_fields=requested_fields,
            )
        else:
            document.extraction_result.extracted_data = extracted_data
            document.extraction_result.requested_fields = requested_fields

        session.add(document)
        session.flush()
        return document

    def mark_failed(self, *, session: Session, document: Document, error_message: str) -> Document:
        document.status = ProcessingStatus.FAILED.value
        document.error_message = error_message[:500]
        document.updated_at = datetime.now(timezone.utc)
        session.add(document)
        session.flush()
        return document
