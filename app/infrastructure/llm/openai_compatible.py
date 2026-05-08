from __future__ import annotations

import json
import re
from typing import Any

import requests

from app.core.config import Settings
from app.core.exceptions import LLMExtractionException
from app.core.logging import get_logger
from app.domain.interfaces import LLMClient
from app.domain.template import ExtractionTemplate


class OpenAICompatibleLLMClient(LLMClient):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._log = get_logger("llm")

    def extract_fields(
        self,
        *,
        ocr_text: str,
        template: ExtractionTemplate,
        requested_fields: list[str],
    ) -> dict[str, Any]:
        if not self._settings.llm_endpoint:
            raise LLMExtractionException("LLM endpoint is not configured.")

        prompt = self._build_prompt(
            template=template,
            requested_fields=requested_fields,
            ocr_text=ocr_text,
        )
        payload = {
            "model": self._settings.llm_model,
            "temperature": self._settings.llm_temperature,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a document extraction engine. "
                        "Return a strict JSON object with requested fields only."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        }
        headers = self._build_headers()

        try:
            response = requests.post(
                self._settings.llm_endpoint,
                json=payload,
                headers=headers,
                timeout=self._settings.llm_timeout_seconds,
            )
            response.raise_for_status()
            response_json = response.json()
            raw_text = response_json["choices"][0]["message"]["content"]
            parsed = self._parse_json(raw_text)
            return {field: parsed.get(field) for field in requested_fields}
        except LLMExtractionException:
            raise
        except Exception as exc:  # pragma: no cover
            self._log.exception("llm_request_failed", error=str(exc))
            raise LLMExtractionException(
                "LLM extraction failed.",
                details={"error": str(exc)},
            ) from exc

    def _build_headers(self) -> dict[str, str]:
        provider = self._settings.llm_provider.lower()
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if provider == "azure":
            if not self._settings.llm_api_key:
                raise LLMExtractionException("Azure API key is missing.")
            headers["api-key"] = self._settings.llm_api_key
            return headers

        if provider in {"openai", "local"} and self._settings.llm_api_key:
            headers["Authorization"] = f"Bearer {self._settings.llm_api_key}"
        return headers

    @staticmethod
    def _parse_json(raw_text: str) -> dict[str, Any]:
        if isinstance(raw_text, dict):
            return raw_text

        candidate = raw_text.strip()
        fenced_match = re.search(r"```json\s*(\{.*\})\s*```", candidate, re.DOTALL)
        if fenced_match:
            candidate = fenced_match.group(1)
        else:
            obj_match = re.search(r"(\{.*\})", candidate, re.DOTALL)
            if obj_match:
                candidate = obj_match.group(1)

        try:
            parsed = json.loads(candidate)
            if not isinstance(parsed, dict):
                raise LLMExtractionException("LLM output is not a JSON object.")
            return parsed
        except json.JSONDecodeError as exc:
            raise LLMExtractionException("Unable to parse LLM JSON output.", details={"raw_text": raw_text}) from exc

    @staticmethod
    def _build_prompt(
        *,
        template: ExtractionTemplate,
        requested_fields: list[str],
        ocr_text: str,
    ) -> str:
        description_lines = []
        for field in requested_fields:
            hint = template.field_descriptions.get(field, "No description available.")
            description_lines.append(f"- {field}: {hint}")

        return (
            f"Document Type: {template.doc_type.value}\n"
            f"Fields to extract:\n{chr(10).join(description_lines)}\n\n"
            "Instructions:\n"
            "1. Extract only from OCR text.\n"
            "2. Return null when unavailable.\n"
            "3. Output JSON with these fields only.\n\n"
            f"OCR Text:\n{ocr_text}"
        )


class DisabledLLMClient(LLMClient):
    """Fallback client that allows regex/template extraction when LLM is disabled."""

    def extract_fields(
        self,
        *,
        ocr_text: str,
        template: ExtractionTemplate,
        requested_fields: list[str],
    ) -> dict[str, Any]:
        _ = ocr_text, template
        return {field: None for field in requested_fields}
