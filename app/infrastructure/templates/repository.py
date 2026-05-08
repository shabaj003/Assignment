from __future__ import annotations

from app.domain.enums import DocumentType
from app.domain.interfaces import TemplateRepositoryPort
from app.domain.template import ExtractionTemplate
from app.infrastructure.templates.loader import TemplateLoader


class TemplateRepository(TemplateRepositoryPort):
    def __init__(self, loader: TemplateLoader) -> None:
        self._loader = loader

    def get_template(self, doc_type: DocumentType) -> ExtractionTemplate:
        return self._loader.load(doc_type)
