
from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    AIMessage,
)

from langchain_project_6.repositories.conversation_repository import (
    ConversationRepository,
)


class ConversationService:

    def __init__(self, repository: ConversationRepository):
        self.repository = repository

    def get_history(self, session_id: str) -> list[BaseMessage]:
        return self.repository.get_history(session_id)

    def add_user_message(
        self,
        session_id: str,
        content: str,
    ) -> None:
        self.repository.save_message(
            session_id,
            HumanMessage(content=content),
        )

    def add_ai_message(
        self,
        session_id: str,
        content: str,
    ) -> None:
        self.repository.save_message(
            session_id,
            AIMessage(content=content),
        )

    def clear(self, session_id: str) -> None:
        self.repository.clear_history(session_id)
