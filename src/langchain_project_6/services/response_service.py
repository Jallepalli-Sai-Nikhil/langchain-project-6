from langsmith import traceable

from langchain_project_6.llm.chain import build_chain_with_metadata
from langchain_project_6.schemas.order import Order
from langchain_project_6.services.conversation_service import (
    ConversationService,
)


class ResponseService:

    def __init__(
        self,
        conversation_service: ConversationService,
    ):
        self.conversation_service = conversation_service
        self._chain = None
        self._prompt_metadata: dict[str, str] = {}

    @property
    def chain(self):
        if self._chain is None:
            self._chain, self._prompt_metadata = build_chain_with_metadata()
        return self._chain

    def reload_chain(self) -> None:
        self._chain, self._prompt_metadata = build_chain_with_metadata()

    @traceable(name="order_assistant_answer", run_type="chain")
    def answer(
        self,
        session_id: str,
        order: Order,
        question: str,
    ):
        history = self.conversation_service.get_history(session_id)
        order_context = order.model_dump_json(indent=2)

        active_chain = self.chain
        prompt_version = self._prompt_metadata.get("prompt_version", "local")
        run_config = {
            "metadata": {
                "session_id": session_id,
                "order_id": order.order_id,
                **self._prompt_metadata,
            },
            "tags": [
                "order-helper",
                f"prompt-version:{prompt_version}",
            ],
        }

        result = active_chain.invoke(
            {
                "order_context": order_context,
                "history": history,
                "question": question,
            },
            config=run_config,
        )

        self.conversation_service.add_user_message(
            session_id,
            question,
        )

        self.conversation_service.add_ai_message(
            session_id,
            result.answer,
        )

        return result
