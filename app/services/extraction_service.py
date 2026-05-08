from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import DocumentNotFoundException, ValidationException
from app.core.logging import logged_aspect
from app.db.models import Document
from app.db.repositories import DocumentRepository
from app.domain.enums import DocumentType
from app.domain.interfaces import OCREngine, TemplateRepositoryPort
from app.schemas.document import DocumentDetailsResponse, ExtractDocumentResponse
from app.services.extractors import ExtractorFactory
from app.services.file_storage import LocalFileStorage


class ExtractionService:
    def __init__(
        self,
        *,
        ocr_engine: OCREngine,
        template_repository: TemplateRepositoryPort,
        extractor_factory: ExtractorFactory,
        file_storage: LocalFileStorage,
        document_repository: DocumentRepository,
    ) -> None:
        self._ocr_engine = ocr_engine
        self._template_repository = template_repository
        self._extractor_factory = extractor_factory
        self._file_storage = file_storage
        self._document_repository = document_repository

    @logged_aspect("extract_document")
    def extract_from_upload(
        self,
        *,
        session: Session,
        file_name: str,
        file_bytes: bytes,
        document_type: DocumentType,
        output_fields: list[str] | None = None,
    ) -> ExtractDocumentResponse:
        if not file_name:
            raise ValidationException("Uploaded file is missing a filename.")
        if not file_bytes:
            raise ValidationException("Uploaded file is empty.")

        saved_path = self._file_storage.save(file_name=file_name, content=file_bytes)
        document = self._document_repository.create_document(
            session=session,
            file_name=file_name,
            file_path=str(saved_path),
            document_type=document_type,
        )
        session.commit()
        session.refresh(document)

        try:
            ocr_text = self._ocr_engine.extract_text(saved_path)
            template = self._template_repository.get_template(document_type)
            extractor = self._extractor_factory.get(document_type)
            extracted_data, requested_fields = extractor.extract(
                ocr_text=ocr_text,
                template=template,
                output_fields=output_fields,
            )
            self._document_repository.mark_completed(
                session=session,
                document=document,
                raw_text=ocr_text,
                extracted_data=extracted_data,
                requested_fields=requested_fields,
            )
            session.commit()
            session.refresh(document)
            return self._to_extract_response(document)
        except Exception as exc:
            self._document_repository.mark_failed(session=session, document=document, error_message=str(exc))
            session.commit()
            raise

    @logged_aspect("get_document_details")
    def get_document_details(self, *, session: Session, document_id: str) -> DocumentDetailsResponse:
        document = self._document_repository.get_by_id(session=session, document_id=document_id)
        if document is None:
            raise DocumentNotFoundException(f"Document '{document_id}' was not found.")
        return self._to_detail_response(document)

    @staticmethod
    def _to_extract_response(document: Document) -> ExtractDocumentResponse:
        extracted_data = document.extraction_result.extracted_data if document.extraction_result else {}
        requested_fields = document.extraction_result.requested_fields if document.extraction_result else []
        raw_text_preview = (document.raw_text or "")[:400]
        return ExtractDocumentResponse(
            document_id=document.id,
            document_type=DocumentType(document.document_type),
            status=document.status,
            extracted_data=extracted_data,
            requested_fields=requested_fields,
            created_at=document.created_at,
            raw_text_preview=raw_text_preview,
        )

    @staticmethod
    def _to_detail_response(document: Document) -> DocumentDetailsResponse:
        extracted_data = document.extraction_result.extracted_data if document.extraction_result else None
        requested_fields = document.extraction_result.requested_fields if document.extraction_result else None
        return DocumentDetailsResponse(
            document_id=document.id,
            file_name=document.file_name,
            document_type=DocumentType(document.document_type),
            status=document.status,
            extracted_data=extracted_data,
            requested_fields=requested_fields,
            error_message=document.error_message,
            created_at=document.created_at,
            updated_at=document.updated_at,
        )
