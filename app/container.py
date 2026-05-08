from __future__ import annotations

from dependency_injector import containers, providers
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.db.repositories import DocumentRepository
from app.domain.interfaces import LLMClient
from app.infrastructure.llm.openai_compatible import DisabledLLMClient, OpenAICompatibleLLMClient
from app.infrastructure.ocr.tesseract_engine import TesseractOCREngine
from app.infrastructure.templates.loader import TemplateLoader
from app.infrastructure.templates.repository import TemplateRepository
from app.services.extraction_service import ExtractionService
from app.services.extractors import ExtractorFactory
from app.services.file_storage import LocalFileStorage
from app.services.post_processor import RegexPostProcessor


def build_llm_client(settings: Settings) -> LLMClient:
    provider = settings.llm_provider.lower()
    if provider == "disabled":
        return DisabledLLMClient()
    return OpenAICompatibleLLMClient(settings=settings)


class Container(containers.DeclarativeContainer):
    settings = providers.Singleton(get_settings)

    engine = providers.Singleton(
        create_engine,
        url=settings.provided.database_url,
        future=True,
        pool_pre_ping=True,
    )
    session_factory = providers.Singleton(
        sessionmaker,
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
        class_=Session,
    )

    template_loader = providers.Singleton(
        TemplateLoader,
        template_dir=settings.provided.template_dir,
    )
    template_repository = providers.Singleton(TemplateRepository, loader=template_loader)

    ocr_engine = providers.Singleton(TesseractOCREngine, settings=settings)
    llm_client = providers.Singleton(build_llm_client, settings=settings)
    post_processor = providers.Singleton(RegexPostProcessor)
    extractor_factory = providers.Singleton(
        ExtractorFactory,
        llm_client=llm_client,
        post_processor=post_processor,
    )

    file_storage = providers.Singleton(
        LocalFileStorage,
        storage_dir=settings.provided.storage_dir,
    )
    document_repository = providers.Singleton(DocumentRepository)

    extraction_service = providers.Factory(
        ExtractionService,
        ocr_engine=ocr_engine,
        template_repository=template_repository,
        extractor_factory=extractor_factory,
        file_storage=file_storage,
        document_repository=document_repository,
    )
