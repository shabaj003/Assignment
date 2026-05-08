from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.domain.enums import DocumentType
from app.domain.interfaces import LLMClient
from app.domain.template import ExtractionTemplate
from app.services.post_processor import RegexPostProcessor


class BaseDocumentExtractor(ABC):
    """Template Method pattern for document extraction."""

    def __init__(self, llm_client: LLMClient, post_processor: RegexPostProcessor) -> None:
        self._llm_client = llm_client
        self._post_processor = post_processor

    def extract(
        self,
        *,
        ocr_text: str,
        template: ExtractionTemplate,
        output_fields: list[str] | None = None,
    ) -> tuple[dict[str, Any], list[str]]:
        requested_fields = output_fields or template.default_output_fields
        llm_data = self._llm_client.extract_fields(
            ocr_text=ocr_text,
            template=template,
            requested_fields=requested_fields,
        )
        merged = self._post_processor.fill_missing(
            base_data=llm_data,
            ocr_text=ocr_text,
            template=template,
            requested_fields=requested_fields,
        )
        normalized = self.normalize(merged)
        filtered = {field: normalized.get(field) for field in requested_fields}
        return filtered, requested_fields

    @abstractmethod
    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError


class AadhaarExtractor(BaseDocumentExtractor):
    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        aadhaar = data.get("aadhaar_number")
        if isinstance(aadhaar, str):
            data["aadhaar_number"] = aadhaar.replace(" ", "")
        return data


class DrivingLicenceExtractor(BaseDocumentExtractor):
    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        dl_number = data.get("licence_number")
        if isinstance(dl_number, str):
            data["licence_number"] = dl_number.upper().replace(" ", "")
        return data


class PassportExtractor(BaseDocumentExtractor):
    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        passport_number = data.get("passport_number")
        if isinstance(passport_number, str):
            data["passport_number"] = passport_number.upper().strip()
        return data


class InvoiceExtractor(BaseDocumentExtractor):
    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        amount = data.get("total_amount")
        if isinstance(amount, str):
            data["total_amount"] = amount.replace(",", "").strip()
        return data


class ExtractorFactory:
    """Factory + Strategy pattern for document-specific extraction behavior."""

    def __init__(self, llm_client: LLMClient, post_processor: RegexPostProcessor) -> None:
        self._strategies: dict[DocumentType, BaseDocumentExtractor] = {
            DocumentType.AADHAAR_CARD: AadhaarExtractor(llm_client, post_processor),
            DocumentType.DRIVING_LICENCE: DrivingLicenceExtractor(llm_client, post_processor),
            DocumentType.PASSPORT: PassportExtractor(llm_client, post_processor),
            DocumentType.INVOICE: InvoiceExtractor(llm_client, post_processor),
        }

    def get(self, document_type: DocumentType) -> BaseDocumentExtractor:
        return self._strategies[document_type]
