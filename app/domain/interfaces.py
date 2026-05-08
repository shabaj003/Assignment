from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from app.domain.enums import DocumentType
from app.domain.template import ExtractionTemplate


class OCREngine(ABC):
    @abstractmethod
    def extract_text(self, file_path: Path) -> str:
        raise NotImplementedError


class LLMClient(ABC):
    @abstractmethod
    def extract_fields(
        self,
        *,
        ocr_text: str,
        template: ExtractionTemplate,
        requested_fields: list[str],
    ) -> dict[str, Any]:
        raise NotImplementedError


class TemplateRepositoryPort(ABC):
    @abstractmethod
    def get_template(self, doc_type: DocumentType) -> ExtractionTemplate:
        raise NotImplementedError
