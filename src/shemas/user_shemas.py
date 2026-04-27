from pydantic import BaseModel
from datetime import datetime

from src.shemas.trainer_shemas import TrainerDto


class ExtendSubscriptionRequest(BaseModel):
    months: int


class UserWithTrainerDto(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    phone: str | None = None
    subscription_end_at: datetime | None = None
    registered_at: datetime | None = None
    subscription_days_left: int | None = None
    trainer: TrainerDto | None = None


class UserFullInfoDto(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    phone: str | None = None
    subscription_end_at: datetime | None = None
    trainer_full_name: str | None = None


class ClientListItemDto(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str | None = None
    subscription_days_left: int | None = None
    trainings_count: int


