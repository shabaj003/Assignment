from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from app.core.exceptions import TemplateNotFoundException, ValidationException
from app.domain.enums import DocumentType
from app.domain.template import ExtractionTemplate


class TemplateLoader:
    def __init__(self, template_dir: Path) -> None:
        self._template_dir = Path(template_dir)

    def load(self, doc_type: DocumentType) -> ExtractionTemplate:
        template_path = self._template_dir / f"{doc_type.value}.yaml"
        if not template_path.exists():
            raise TemplateNotFoundException(
                f"Template file missing for '{doc_type.value}'",
                details={"template_path": str(template_path)},
            )

        try:
            raw = yaml.safe_load(template_path.read_text(encoding="utf-8"))
        except Exception as exc:  # pragma: no cover
            raise ValidationException(
                f"Template parse failed for '{doc_type.value}'",
                details={"error": str(exc)},
            ) from exc

        return self._to_template(doc_type=doc_type, raw=raw)

    @staticmethod
    def _to_template(*, doc_type: DocumentType, raw: dict[str, Any]) -> ExtractionTemplate:
        fields = raw.get("default_output_fields")
        if not isinstance(fields, list) or not fields:
            raise ValidationException(
                f"Template '{doc_type.value}' is missing default_output_fields."
            )
        if any(not isinstance(field, str) for field in fields):
            raise ValidationException(f"Template '{doc_type.value}' has non-string output fields.")

        field_descriptions = raw.get("field_descriptions", {}) or {}
        regex_patterns = raw.get("regex_patterns", {}) or {}

        if not isinstance(field_descriptions, dict) or not isinstance(regex_patterns, dict):
            raise ValidationException(f"Template '{doc_type.value}' has invalid mapping sections.")

        return ExtractionTemplate(
            doc_type=doc_type,
            default_output_fields=fields,
            field_descriptions={str(k): str(v) for k, v in field_descriptions.items()},
            regex_patterns={str(k): str(v) for k, v in regex_patterns.items()},
        )
