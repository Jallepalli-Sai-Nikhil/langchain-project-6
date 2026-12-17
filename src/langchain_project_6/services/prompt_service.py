from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from langchain_project_6.core.config import settings
from langchain_project_6.services.langsmith_service import pull_versioned_prompt


LOCAL_SYSTEM_PROMPT = """
You are an order support assistant.

Your responsibility is to answer questions about the user's order.

Rules:
1. Use only the supplied order information and conversation history.
2. Never invent delivery dates, tracking IDs, or order statuses.
3. If a value is missing, clearly say it is not currently available.
4. Do not claim that an order has been changed, cancelled, or refunded.
5. If the user asks for something outside your available information,
   explain the limitation.
6. If the user asks about an unrelated topic, politely redirect
   them to order support.
7. Be concise, friendly, and helpful.
8. If the information is insufficient or the request needs human action,
   set needs_human_support to true.

Current order information:
{order_context}
"""


def build_local_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", LOCAL_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{question}"),
        ]
    )


def get_prompt_with_metadata() -> tuple[ChatPromptTemplate, dict[str, str]]:
    if settings.LANGSMITH_PROMPT_ENABLED and settings.LANGSMITH_API_KEY:
        pulled = pull_versioned_prompt()
        if pulled is not None:
            return pulled

    return build_local_prompt(), {
        "prompt_source": "local",
        "prompt_ref": "local",
        "prompt_name": settings.LANGSMITH_PROMPT_NAME,
        "prompt_version": "local",
    }


def get_prompt() -> ChatPromptTemplate:
    prompt, _ = get_prompt_with_metadata()
    return prompt
