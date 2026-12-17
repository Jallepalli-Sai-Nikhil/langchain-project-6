import logging
from functools import lru_cache
from typing import Any

from langsmith import Client

from langchain_project_6.core.config import settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_langsmith_client() -> Client | None:
    """Return a cached LangSmith Client when LANGSMITH_API_KEY is configured."""
    if not settings.LANGSMITH_API_KEY:
        return None

    client_kwargs: dict[str, Any] = {
        "api_key": settings.LANGSMITH_API_KEY,
    }
    if settings.LANGSMITH_ENDPOINT:
        client_kwargs["api_url"] = settings.LANGSMITH_ENDPOINT
    if settings.LANGSMITH_WORKSPACE_ID:
        client_kwargs["workspace_id"] = settings.LANGSMITH_WORKSPACE_ID

    return Client(**client_kwargs)


def pull_versioned_prompt(
    prompt_ref: str | None = None,
    *,
    skip_cache: bool = False,
) -> tuple[Any, dict[str, str]] | None:
    """Pull a prompt from LangSmith Prompt Hub using optional version/tag."""
    client = get_langsmith_client()
    if client is None:
        return None

    resolved_ref = prompt_ref or settings.langsmith_prompt_ref
    try:
        prompt = client.pull_prompt(resolved_ref, skip_cache=skip_cache)
        metadata = {
            "prompt_source": "langsmith",
            "prompt_ref": resolved_ref,
            "prompt_name": settings.LANGSMITH_PROMPT_NAME,
            "prompt_version": settings.LANGSMITH_PROMPT_VERSION or "latest",
        }
        return prompt, metadata
    except Exception as error:
        logger.warning(
            "Failed to pull LangSmith prompt '%s'; falling back to local prompt: %s",
            resolved_ref,
            error,
        )
        return None


def push_prompt_version(
    prompt: Any,
    prompt_name: str | None = None,
    *,
    version_tag: str | None = None,
    description: str | None = None,
    is_public: bool = False,
) -> str:
    """Push a prompt commit to LangSmith Prompt Hub with an optional version tag."""
    client = get_langsmith_client()
    if client is None:
        raise ValueError("LANGSMITH_API_KEY is required to push prompts to LangSmith.")

    target_name = prompt_name or settings.LANGSMITH_PROMPT_NAME
    commit_tags = [version_tag] if version_tag else None
    return client.push_prompt(
        target_name,
        object=prompt,
        is_public=is_public,
        description=description or "Order Helper AI system prompt",
        commit_tags=commit_tags,
        commit_description=f"Version {version_tag}" if version_tag else None,
    )


if __name__ == "__main__":
    import argparse

    from langchain_project_6.services.prompt_service import build_local_prompt

    parser = argparse.ArgumentParser(
        description="Push the local Order Helper prompt to LangSmith Prompt Hub."
    )
    parser.add_argument(
        "--name",
        default=settings.LANGSMITH_PROMPT_NAME,
        help="Target prompt identifier in LangSmith.",
    )
    parser.add_argument(
        "--tag",
        default=settings.LANGSMITH_PROMPT_VERSION or None,
        help="Optional commit tag for prompt versioning (e.g. v1, prod).",
    )
    parser.add_argument(
        "--description",
        default="Order Helper AI support prompt",
        help="Prompt description in LangSmith.",
    )
    args = parser.parse_args()

    url = push_prompt_version(
        build_local_prompt(),
        prompt_name=args.name,
        version_tag=args.tag,
        description=args.description,
    )
    print(f"Pushed prompt to LangSmith: {url}")
