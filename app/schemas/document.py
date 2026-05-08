from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums import DocumentType


class ExtractDocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_id: str
    document_type: DocumentType
    status: str
    extracted_data: dict[str, Any]
    requested_fields: list[str]
    created_at: datetime
    raw_text_preview: str = Field(default="")


class DocumentDetailsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_id: str
    file_name: str
    document_type: DocumentType
    status: str
    extracted_data: dict[str, Any] | None = None
    requested_fields: list[str] | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime
