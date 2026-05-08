from __future__ import annotations

from fastapi import status


class AppException(Exception):
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"

    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ValidationException(AppException):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    error_code = "validation_error"


class TemplateNotFoundException(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "template_not_found"


class OCRException(AppException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "ocr_error"


class LLMExtractionException(AppException):
    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = "llm_extraction_error"


class StorageException(AppException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "storage_error"


class DocumentNotFoundException(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "document_not_found"
