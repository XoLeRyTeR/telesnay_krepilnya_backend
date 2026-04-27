import math
from datetime import datetime, timezone
import bcrypt
from sqlalchemy.exc import SQLAlchemyError

from src.repositories.DbRepository import DbRepository
from src.models.trainer import Trainer
from src.models.user import User
from src.shemas.trainer_shemas import CreateTrainerRequest, TrainerDto, UpdateTrainerRequest
from src.shemas.user_shemas import ClientListItemDto


class TrainerService:
    def __init__(self, Repository: DbRepository):
        self.db = Repository

    async def get_all_trainers(self) -> list[TrainerDto]:
        trainers = await self.db.trainers.get_list()

        return [self._to_trainer_dto(trainer) for trainer in trainers]

    @staticmethod
    def _hash_password(password: str) -> str:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    @staticmethod
    def _to_trainer_dto(trainer: Trainer) -> TrainerDto:
        return TrainerDto(
            user_id=trainer.user_id,
            login=trainer.user.login if trainer.user else "",
            first_name=trainer.user.first_name if trainer.user else "",
            last_name=trainer.user.last_name if trainer.user else "",
            phone=trainer.phone,
            photo_base64=trainer.photo_base64,
            specialization=trainer.specialization,
            experience_years=trainer.experience_years,
            bio=trainer.bio,
            achievements=trainer.achievements,
            rating=float(trainer.rating),
        )

    async def create_trainer(self, data: CreateTrainerRequest) -> TrainerDto:
        try:
            existing_user = await self.db.users.get_by_login(data.login)
            if existing_user is not None:
                raise ValueError("Login already exists")

            existing_trainer = await self.db.trainers.get_by_phone(data.phone)
            if existing_trainer is not None:
                raise ValueError("Phone already exists")

            user = User(
                login=data.login,
                password_hash=self._hash_password(data.password),
                first_name=data.first_name,
                last_name=data.last_name,
                role="trainer",
            )
            await self.db.users.create(user)
            await self.db.flush()

            trainer = Trainer(
                user_id=user.id,
                phone=data.phone,
                photo_base64=data.photo_base64,
                specialization=data.specialization,
                experience_years=data.experience_years,
                bio=data.bio,
                achievements=data.achievements,
                rating=data.rating,
            )
            await self.db.trainers.create(trainer)
            await self.db.save()

            created_trainer = await self.db.trainers.get_item(user.id)
            if created_trainer is None:
                raise ValueError("Trainer not found")

            return self._to_trainer_dto(created_trainer)
        except SQLAlchemyError:
            await self.db.rollback()
            raise
        except Exception:
            await self.db.rollback()
            raise

    async def update_trainer(self, trainer_id: int, data: UpdateTrainerRequest) -> TrainerDto:
        try:
            trainer = await self.db.trainers.get_item(trainer_id)
            if trainer is None:
                raise ValueError("Trainer not found")

            if trainer.user is None:
                raise ValueError("User not found")

            existing_user = await self.db.users.get_by_login(data.login)
            if existing_user is not None and existing_user.id != trainer_id:
                raise ValueError("Login already exists")

            existing_trainer = await self.db.trainers.get_by_phone(data.phone)
            if existing_trainer is not None and existing_trainer.user_id != trainer_id:
                raise ValueError("Phone already exists")

            trainer.user.login = data.login
            trainer.user.first_name = data.first_name
            trainer.user.last_name = data.last_name

            trainer.phone = data.phone
            trainer.photo_base64 = data.photo_base64
            trainer.specialization = data.specialization
            trainer.experience_years = data.experience_years
            trainer.bio = data.bio
            trainer.achievements = data.achievements
            trainer.rating = data.rating

            await self.db.save()

            updated_trainer = await self.db.trainers.get_item(trainer_id)
            if updated_trainer is None:
                raise ValueError("Trainer not found")

            return self._to_trainer_dto(updated_trainer)
        except SQLAlchemyError:
            await self.db.rollback()
            raise
        except Exception:
            await self.db.rollback()
            raise

    @staticmethod
    def _subscription_days_left(subscription_end_at: datetime | None) -> int | None:
        if subscription_end_at is None:
            return None

        end_at = subscription_end_at
        if end_at.tzinfo is None:
            end_at = end_at.replace(tzinfo=timezone.utc)
        else:
            end_at = end_at.astimezone(timezone.utc)

        now = datetime.now(timezone.utc)
        remaining_seconds = (end_at - now).total_seconds()
        if remaining_seconds <= 0:
            return 0
        return int(math.ceil(remaining_seconds / 86400))

    async def get_clients_for_trainer(self, trainer_id: int) -> list[ClientListItemDto]:
        clients = await self.db.clients.get_by_trainer_id(trainer_id)
        result: list[ClientListItemDto] = []

        for client in clients:
            user = await self.db.users.get_item(client.user_id)
            if user is None:
                continue

            trainings_count = await self.db.trainings.count_for_client(client.user_id)
            result.append(
                ClientListItemDto(
                    id=client.user_id,
                    full_name=f"{user.first_name} {user.last_name}".strip(),
                    email=user.login,
                    phone=client.phone,
                    subscription_days_left=self._subscription_days_left(client.subscription_end_at),
                    trainings_count=trainings_count,
                )
            )

        return result

