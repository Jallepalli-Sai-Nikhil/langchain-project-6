
from fastapi import APIRouter, HTTPException

from langchain_project_6.schemas.chat import ChatRequest
from langchain_project_6.schemas.response import ChatResponse
from langchain_project_6.services.order_service import (
    OrderNotFoundError,
    OrderService,
)
from langchain_project_6.repositories.order_repository import OrderRepository
from langchain_project_6.services.state import conversation_service
from langchain_project_6.services.response_service import ResponseService


router = APIRouter(prefix="/api/chat", tags=["Chat"])

order_service = OrderService(OrderRepository())

response_service = ResponseService(
    conversation_service
)


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        order = order_service.get_order(request.order_id)

        result = response_service.answer(
            session_id=request.session_id,
            order=order,
            question=request.message,
        )

        return ChatResponse(
            answer=result.answer,
            status=result.status,
            needs_human_support=result.needs_human_support,
        )

    except OrderNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="The AI assistant is temporarily unavailable.",
        )
