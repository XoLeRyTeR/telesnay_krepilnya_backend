from datetime import datetime, timezone
import logging

from sqlalchemy.exc import SQLAlchemyError

from src.models.training import Training
from src.repositories.DbRepository import DbRepository
from src.shemas.training_shemas import CreateTrainingRequest, CreateTrainingResponse, TrainingListItemDto


class TrainingService:
    def __init__(self, Repository: DbRepository):
        self.db = Repository
        self.logger = logging.getLogger(__name__)

    @staticmethod
    def _to_db_naive_datetime(value: datetime) -> datetime:
        # training.scheduled_at -> TIMESTAMP WITHOUT TIME ZONE
        if value.tzinfo is None:
            return value
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    @staticmethod
    def _full_name(first_name: str | None, last_name: str | None) -> str:
        return f"{first_name or ''} {last_name or ''}".strip()

    async def get_trainings_for_user(self, user_id: int, role: str) -> list[TrainingListItemDto]:
        if role == "trainer":
            trainings = await self.db.trainings.get_by_trainer_id(user_id)
        elif role == "client":
            trainings = await self.db.trainings.get_by_client_id(user_id)
        else:
            raise ValueError("Access denied")

        result: list[TrainingListItemDto] = []
        for training in trainings:
            counterpart_id = training.client_id if role == "trainer" else training.trainer_id
            counterpart_user = await self.db.users.get_item(counterpart_id)
            full_name = self._full_name(
                counterpart_user.first_name if counterpart_user else None,
                counterpart_user.last_name if counterpart_user else None,
            )
            result.append(
                TrainingListItemDto(
                    trainer_id=training.trainer_id,
                    user_id=counterpart_id,
                    date=training.scheduled_at,
                    duration_minutes=training.duration_minutes,
                    description=training.description,
                    full_name=full_name,
                )
            )

        return result

    async def create_training(self, trainer_id: int, data: CreateTrainingRequest) -> CreateTrainingResponse:
        try:
            trainer = await self.db.trainers.get_item(trainer_id)
            if trainer is None:
                raise ValueError("Trainer not found")

            client = await self.db.clients.get_item(data.client_id)
            if client is None:
                raise ValueError("Client not found")

            training = Training(
                trainer_id=trainer_id,
                client_id=data.client_id,
                scheduled_at=self._to_db_naive_datetime(data.date),
                duration_minutes=data.duration_minutes,
                description=data.description.strip(),
            )
            await self.db.trainings.create(training)
            await self.db.flush()
            await self.db.save()

            return CreateTrainingResponse(
                id=training.id,
                trainer_id=training.trainer_id,
                client_id=training.client_id,
                date=training.scheduled_at,
                duration_minutes=training.duration_minutes,
                description=training.description,
            )
        except SQLAlchemyError:
            self.logger.exception(
                "Failed to create training (sql): trainer_id=%s client_id=%s date=%s duration=%s",
                trainer_id,
                data.client_id,
                data.date,
                data.duration_minutes,
            )
            await self.db.rollback()
            raise
        except Exception:
            self.logger.exception(
                "Failed to create training: trainer_id=%s client_id=%s date=%s duration=%s",
                trainer_id,
                data.client_id,
                data.date,
                data.duration_minutes,
            )
            await self.db.rollback()
            raise


