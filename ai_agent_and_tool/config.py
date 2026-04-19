import logging

from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    LLM_API_KEY: str
    LLM_CHAT_MODEL: str = "gemini-3-flash-preview"
    LLM_BASE_URL: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    LLM_EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMAIL_PASSWORD: str = ""


settings = Settings()

