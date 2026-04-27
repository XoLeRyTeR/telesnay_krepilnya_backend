from typing import Literal

from pydantic import BaseModel, Field


class CreateTrainerRequest(BaseModel):
    trainer_id: int = Field(..., gt=0)
    message: str = Field(..., min_length=1, max_length=1000)


class TrainerProcessingRequestDto(BaseModel):
    id: int
    created_at: str
    message: str
    client_full_name: str
    email: str
    phone: str


class UpdateTrainerRequestStatus(BaseModel):
    request_id: int = Field(..., gt=0)
    status: Literal["accepted", "rejected"]

