
from langchain_project_6.core.exceptions import OrderNotFoundError
from langchain_project_6.repositories.order_repository import OrderRepository
from langchain_project_6.schemas.order import Order


class OrderService:

    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def get_all_orders(self) -> list[Order]:
        return self.repository.get_all()

    def get_order(self, order_id: str) -> Order:
        order = self.repository.get_by_id(order_id)

        if order is None:
            raise OrderNotFoundError(
                f"Order {order_id} was not found"
            )

        return order
