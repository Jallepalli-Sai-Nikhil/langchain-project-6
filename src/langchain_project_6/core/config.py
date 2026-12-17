import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GOOGLE_API_KEY: str = ""

    PRIMARY_MODEL: str = "gemini-3.8-flash"
    FALLBACK_MODEL: str = "gemini-3.5-flash-lite"

    TEMPERATURE: float = 0.2
    MAX_OUTPUT_TOKENS: int = 500
    STOP_SEQUENCES: str = ""

    LANGSMITH_TRACING: bool = False
    LANGSMITH_API_KEY: str = ""
    LANGSMITH_PROJECT: str = "order-helper-ai"
    LANGSMITH_ENDPOINT: str = ""
    LANGSMITH_WORKSPACE_ID: str = ""

    LANGSMITH_PROMPT_ENABLED: bool = False
    LANGSMITH_PROMPT_NAME: str = "order-helper-prompt"
    LANGSMITH_PROMPT_VERSION: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def stop_sequences_list(self) -> list[str]:
        return [item.strip() for item in self.STOP_SEQUENCES.split(",") if item.strip()]

    @property
    def langsmith_prompt_ref(self) -> str:
        if self.LANGSMITH_PROMPT_VERSION:
            return f"{self.LANGSMITH_PROMPT_NAME}:{self.LANGSMITH_PROMPT_VERSION}"
        return self.LANGSMITH_PROMPT_NAME


def configure_langsmith_env(loaded: Settings) -> None:
    if not (loaded.LANGSMITH_TRACING and loaded.LANGSMITH_API_KEY):
        return

    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGSMITH_API_KEY"] = loaded.LANGSMITH_API_KEY
    os.environ["LANGCHAIN_API_KEY"] = loaded.LANGSMITH_API_KEY
    os.environ["LANGSMITH_PROJECT"] = loaded.LANGSMITH_PROJECT
    os.environ["LANGCHAIN_PROJECT"] = loaded.LANGSMITH_PROJECT
    if loaded.LANGSMITH_ENDPOINT:
        os.environ["LANGSMITH_ENDPOINT"] = loaded.LANGSMITH_ENDPOINT
        os.environ["LANGCHAIN_ENDPOINT"] = loaded.LANGSMITH_ENDPOINT
    if loaded.LANGSMITH_WORKSPACE_ID:
        os.environ["LANGSMITH_WORKSPACE_ID"] = loaded.LANGSMITH_WORKSPACE_ID


@lru_cache
def get_settings() -> Settings:
    loaded = Settings()
    configure_langsmith_env(loaded)
    return loaded


settings = get_settings()
