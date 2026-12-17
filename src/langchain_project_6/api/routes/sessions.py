
from fastapi import APIRouter

from langchain_project_6.services.state import conversation_service


router = APIRouter(prefix="/api/sessions", tags=["Sessions"])


@router.delete("/{session_id}")
def clear_session(session_id: str):
    conversation_service.clear(session_id)

    return {
        "message": "Conversation history cleared",
        "session_id": session_id,
    }
