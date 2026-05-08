from __future__ import annotations

import re
from typing import Any

from app.domain.template import ExtractionTemplate


class RegexPostProcessor:
    def fill_missing(
        self,
        *,
        base_data: dict[str, Any],
        ocr_text: str,
        template: ExtractionTemplate,
        requested_fields: list[str],
    ) -> dict[str, Any]:
        merged = dict(base_data)
        for field in requested_fields:
            value = merged.get(field)
            if value is not None and str(value).strip() != "":
                continue

            pattern = template.regex_patterns.get(field)
            if not pattern:
                merged[field] = None
                continue

            match = re.search(pattern, ocr_text, flags=re.IGNORECASE)
            merged[field] = match.group(0).strip() if match else None

        return merged
