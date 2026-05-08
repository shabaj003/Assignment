from enum import Enum


class DocumentType(str, Enum):
    AADHAAR_CARD = "aadhaar_card"
    DRIVING_LICENCE = "driving_licence"
    PASSPORT = "passport"
    INVOICE = "invoice"


class ProcessingStatus(str, Enum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
