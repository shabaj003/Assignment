from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session, get_extraction_service
from app.domain.enums import DocumentType
from app.schemas.document import DocumentDetailsResponse, ExtractDocumentResponse
from app.services.extraction_service import ExtractionService


router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/extract", response_model=ExtractDocumentResponse, status_code=status.HTTP_201_CREATED)
async def extract_document(
    document_type: Annotated[DocumentType, Form(...)],
    file: UploadFile = File(...),
    output_fields: Annotated[str | None, Form()] = None,
    session: Session = Depends(get_db_session),
    extraction_service: ExtractionService = Depends(get_extraction_service),
) -> ExtractDocumentResponse:
    payload = await file.read()
    parsed_fields = (
        [field.strip() for field in output_fields.split(",") if field.strip()]
        if output_fields
        else None
    )
    return extraction_service.extract_from_upload(
        session=session,
        file_name=file.filename or "uploaded_document",
        file_bytes=payload,
        document_type=document_type,
        output_fields=parsed_fields,
    )


@router.get("/{document_id}", response_model=DocumentDetailsResponse)
def get_document_details(
    document_id: str,
    session: Session = Depends(get_db_session),
    extraction_service: ExtractionService = Depends(get_extraction_service),
) -> DocumentDetailsResponse:
    return extraction_service.get_document_details(session=session, document_id=document_id)
