
from pydantic import BaseModel


class Order(BaseModel):
    order_id: str
    product_name: str
    status: str
    order_date: str
    expected_delivery: str | None = None
    tracking_id: str | None = None
    message: str | None = None
