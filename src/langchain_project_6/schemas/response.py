
from pydantic import BaseModel


class ChatResponse(BaseModel):
    answer: str
    status: str
    needs_human_support: bool = False
