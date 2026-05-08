from __future__ import annotations

import uuid
from pathlib import Path

from app.core.exceptions import StorageException


class LocalFileStorage:
    def __init__(self, storage_dir: Path) -> None:
        self._storage_dir = Path(storage_dir)
        self._storage_dir.mkdir(parents=True, exist_ok=True)

    def save(self, *, file_name: str, content: bytes) -> Path:
        safe_name = file_name.replace(" ", "_")
        final_name = f"{uuid.uuid4()}_{safe_name}"
        path = self._storage_dir / final_name
        try:
            path.write_bytes(content)
            return path
        except Exception as exc:  # pragma: no cover
            raise StorageException(
                "Failed to store uploaded file.",
                details={"error": str(exc), "file_name": file_name},
            ) from exc
