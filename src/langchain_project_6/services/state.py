
from langchain_project_6.repositories.conversation_repository import (
    ConversationRepository,
)
from langchain_project_6.services.conversation_service import (
    ConversationService,
)


conversation_repository = ConversationRepository()

conversation_service = ConversationService(
    conversation_repository
)
