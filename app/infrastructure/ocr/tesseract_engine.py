from __future__ import annotations

import shutil
from pathlib import Path

import pytesseract
from pytesseract.pytesseract import TesseractNotFoundError
from PIL import Image

from app.core.config import Settings
from app.core.exceptions import OCRException
from app.core.logging import get_logger
from app.domain.interfaces import OCREngine


class TesseractOCREngine(OCREngine):
    def __init__(self, settings: Settings) -> None:
        self._log = get_logger("ocr")
        self._configured_cmd = (settings.tesseract_cmd or "").strip()
        self._checked_locations: list[str] = []
        resolved_cmd = self._resolve_tesseract_cmd(self._configured_cmd)
        self._resolved_cmd = resolved_cmd
        if resolved_cmd:
            pytesseract.pytesseract.tesseract_cmd = resolved_cmd
            self._log.info("tesseract_command_resolved", tesseract_cmd=resolved_cmd)
        else:
            self._log.warning(
                "tesseract_command_not_found",
                configured_tesseract_cmd=self._configured_cmd or None,
                checked_locations=self._checked_locations,
            )

    def _resolve_tesseract_cmd(self, configured_cmd: str) -> str | None:
        candidates: list[str] = []

        if configured_cmd:
            normalized = configured_cmd.strip('"').strip()
            candidates.append(normalized)

        which_result = shutil.which("tesseract")
        if which_result:
            candidates.append(which_result)

        common_windows_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]
        candidates.extend(common_windows_paths)

        for candidate in candidates:
            if candidate in self._checked_locations:
                continue
            self._checked_locations.append(candidate)
            if Path(candidate).exists():
                return candidate
        return None

    def extract_text(self, file_path: Path) -> str:
        if not self._resolved_cmd:
            raise OCRException(
                "Tesseract executable could not be resolved.",
                details={
                    "configured_tesseract_cmd": self._configured_cmd or None,
                    "checked_locations": self._checked_locations,
                    "hint": "Set TESSERACT_CMD to tesseract.exe (not installer .exe) and restart backend.",
                },
            )

        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            cleaned = text.strip()
            if not cleaned:
                raise OCRException("OCR returned empty text. Check image quality or OCR configuration.")
            return cleaned
        except TesseractNotFoundError as exc:
            raise OCRException(
                "Tesseract is not available to pytesseract.",
                details={
                    "configured_tesseract_cmd": self._configured_cmd or None,
                    "resolved_tesseract_cmd": self._resolved_cmd,
                    "checked_locations": self._checked_locations,
                    "error": str(exc),
                },
            ) from exc
        except OCRException:
            raise
        except Exception as exc:  # pragma: no cover
            raise OCRException(f"OCR failed for file '{file_path.name}'", details={"error": str(exc)}) from exc
