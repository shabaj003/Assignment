from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import DocumentNotFoundException
from app.db.repositories import DocumentRepository
from app.domain.enums import DocumentType
from app.domain.interfaces import LLMClient, OCREngine, TemplateRepositoryPort
from app.domain.template import ExtractionTemplate
from app.services.extraction_service import ExtractionService
from app.services.extractors import ExtractorFactory
from app.services.file_storage import LocalFileStorage
from app.services.post_processor import RegexPostProcessor


class FakeOCREngine(OCREngine):
    def extract_text(self, file_path: Path) -> str:
        _ = file_path
        return "Name: John Doe Aadhaar Number 1234 5678 9012 DOB 01/01/1990"


class FakeLLMClient(LLMClient):
    def extract_fields(self, *, ocr_text: str, template: ExtractionTemplate, requested_fields: list[str]):
        _ = ocr_text, template
        return {
            field: {
                "name": "John Doe",
                "aadhaar_number": "1234 5678 9012",
                "dob": None,
            }.get(field)
            for field in requested_fields
        }


class FakeTemplateRepository(TemplateRepositoryPort):
    def get_template(self, doc_type: DocumentType) -> ExtractionTemplate:
        _ = doc_type
        return ExtractionTemplate(
            doc_type=DocumentType.AADHAAR_CARD,
            default_output_fields=["name", "aadhaar_number", "dob"],
            field_descriptions={},
            regex_patterns={"dob": r"\b\d{2}/\d{2}/\d{4}\b"},
        )


def build_service(storage_dir: Path) -> ExtractionService:
    storage_dir.mkdir(parents=True, exist_ok=True)
    return ExtractionService(
        ocr_engine=FakeOCREngine(),
        template_repository=FakeTemplateRepository(),
        extractor_factory=ExtractorFactory(FakeLLMClient(), RegexPostProcessor()),
        file_storage=LocalFileStorage(storage_dir),
        document_repository=DocumentRepository(),
    )


def test_extract_from_upload_returns_data(db_session: Session, sample_image_bytes: bytes) -> None:
    service = build_service(Path("tests_workdir/test_extract"))
    result = service.extract_from_upload(
        session=db_session,
        file_name="aadhaar.jpg",
        file_bytes=sample_image_bytes,
        document_type=DocumentType.AADHAAR_CARD,
        output_fields=["name", "aadhaar_number", "dob"],
    )

    assert result.status == "completed"
    assert result.extracted_data["name"] == "John Doe"
    assert result.extracted_data["aadhaar_number"] == "123456789012"
    assert result.extracted_data["dob"] == "01/01/1990"


def test_get_document_details_not_found(db_session: Session) -> None:
    service = build_service(Path("tests_workdir/test_not_found"))
    with pytest.raises(DocumentNotFoundException):
        service.get_document_details(session=db_session, document_id="missing-id")
