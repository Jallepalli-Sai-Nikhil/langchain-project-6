
import json
from pathlib import Path

from langchain_project_6.schemas.order import Order


class OrderRepository:

    def __init__(self):
        self.data_path = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "orders.json"
        )

    def get_all(self) -> list[Order]:
        with self.data_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [Order(**item) for item in data]

    def get_by_id(self, order_id: str) -> Order | None:
        orders = self.get_all()

        for order in orders:
            if order.order_id == order_id:
                return order

        return None
