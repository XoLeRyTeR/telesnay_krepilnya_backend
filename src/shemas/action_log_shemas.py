from datetime import datetime

from pydantic import BaseModel


class ActionLogDto(BaseModel):
    id: int
    created_at: datetime
    user_id: int | None = None
    action: str
    details: str | None = None

