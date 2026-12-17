
from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_project_6.core.config import settings


@lru_cache(maxsize=2)
def create_model(model_name: str) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=settings.TEMPERATURE,
        max_output_tokens=settings.MAX_OUTPUT_TOKENS,
        google_api_key=settings.GOOGLE_API_KEY,
        timeout=30,
        max_retries=1,
    )


def get_primary_model() -> ChatGoogleGenerativeAI:
    return create_model(settings.PRIMARY_MODEL)


def get_fallback_model() -> ChatGoogleGenerativeAI:
    return create_model(settings.FALLBACK_MODEL)
