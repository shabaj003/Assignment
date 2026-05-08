from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Intelligent Document Extraction Platform"
    app_env: str = "dev"
    debug: bool = False
    log_level: str = "INFO"

    database_url: str = "sqlite:///./extraction.db"
    storage_dir: Path = Path("storage/uploads")
    template_dir: Path = Path("app/templates")

    ocr_engine: str = "tesseract"
    tesseract_cmd: str | None = None

    llm_provider: str = "disabled"
    llm_endpoint: str = "https://api.openai.com/v1/chat/completions"
    llm_api_key: str | None = None
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.0
    llm_timeout_seconds: int = 45

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("debug", mode="before")
    @classmethod
    def normalize_debug(cls, value: bool | str) -> bool | str:
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"1", "true", "yes", "on", "debug"}:
                return True
            if normalized in {"0", "false", "no", "off", "release", "prod", "production"}:
                return False
        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
