from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig, RunnableLambda

from langchain_project_6.core.config import settings
from langchain_project_6.llm.model_factory import (
    get_fallback_model,
    get_primary_model,
)
from langchain_project_6.services.prompt_service import get_prompt_with_metadata


class OrderAssistantOutput(BaseModel):
    answer: str = Field(description="Answer for the user")
    status: str = Field(
        description="Order status such as delayed, delivered, processing, cancelled, or unknown"
    )
    needs_human_support: bool = Field(
        description="Whether the user needs assistance from a human agent"
    )


def _with_structured_and_stop(model):
    structured = model.with_structured_output(OrderAssistantOutput)
    stop_sequences = settings.stop_sequences_list
    if stop_sequences:
        return structured.first.bind(stop=stop_sequences) | structured.last
    return structured


def build_chain_with_metadata() -> tuple[RunnableLambda, dict[str, str]]:
    prompt, prompt_metadata = get_prompt_with_metadata()

    primary_chain = prompt | _with_structured_and_stop(get_primary_model())
    fallback_chain = prompt | _with_structured_and_stop(get_fallback_model())

    def invoke_with_fallback(inputs, config: RunnableConfig):
        try:
            return primary_chain.invoke(inputs, config=config)
        except Exception:
            return fallback_chain.invoke(inputs, config=config)

    return RunnableLambda(invoke_with_fallback), prompt_metadata


def build_chain():
    chain, _ = build_chain_with_metadata()
    return chain
