from datetime import date, datetime, time, timezone

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator


class CreateTrainingRequest(BaseModel):
    # Поддерживаем и snake_case, и camelCase для совместимости с фронтендом.
    model_config = ConfigDict(populate_by_name=True)

    client_id: int = Field(..., gt=0, validation_alias=AliasChoices("client_id", "clientId"))
    date: datetime = Field(..., validation_alias=AliasChoices("date", "scheduled_at", "scheduledAt", "trainingDate", "training_date"))
    duration_minutes: int = Field(..., gt=0, validation_alias=AliasChoices("duration_minutes", "durationMinutes"))
    description: str = Field(..., min_length=1, max_length=2000)

    @field_validator("date", mode="before")
    @classmethod
    def normalize_date_only(cls, value):
        if isinstance(value, date) and not isinstance(value, datetime):
            return datetime.combine(value, time.min, tzinfo=timezone.utc)

        if isinstance(value, str):
            normalized = value.strip()
            if len(normalized) == 10:
                return datetime.combine(date.fromisoformat(normalized), time.min, tzinfo=timezone.utc)

        return value


class CreateTrainingResponse(BaseModel):
    id: int
    trainer_id: int
    client_id: int
    date: datetime
    duration_minutes: int
    description: str


class TrainingListItemDto(BaseModel):
    trainer_id: int
    user_id: int
    date: datetime
    duration_minutes: int
    description: str
    full_name: str


