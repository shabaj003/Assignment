from __future__ import annotations

from dataclasses import dataclass, field

from app.domain.enums import DocumentType


@dataclass(frozen=True)
class ExtractionTemplate:
    doc_type: DocumentType
    default_output_fields: list[str]
    field_descriptions: dict[str, str] = field(default_factory=dict)
    regex_patterns: dict[str, str] = field(default_factory=dict)
