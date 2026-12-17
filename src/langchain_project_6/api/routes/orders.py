
from fastapi import APIRouter, HTTPException

from langchain_project_6.repositories.order_repository import OrderRepository
from langchain_project_6.services.order_service import (
    OrderNotFoundError,
    OrderService,
)


router = APIRouter(prefix="/api/orders", tags=["Orders"])

repository = OrderRepository()
order_service = OrderService(repository)


@router.get("")
def get_orders():
    return order_service.get_all_orders()


@router.get("/{order_id}")
def get_order(order_id: str):
    try:
        return order_service.get_order(order_id)

    except OrderNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )
