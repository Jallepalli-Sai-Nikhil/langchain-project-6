
from langchain_core.messages import BaseMessage


class ConversationRepository:

    def __init__(self):
        self._history: dict[str, list[BaseMessage]] = {}

    def get_history(self, session_id: str) -> list[BaseMessage]:
        return self._history.get(session_id, [])

    def save_message(
        self,
        session_id: str,
        message: BaseMessage,
    ) -> None:
        self._history.setdefault(session_id, []).append(message)

    def clear_history(self, session_id: str) -> None:
        self._history.pop(session_id, None)
