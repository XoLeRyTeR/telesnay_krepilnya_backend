from __future__ import annotations

from datetime import datetime, timezone, timedelta
import math

from sqlalchemy.exc import SQLAlchemyError

from src.models.action_log import ActionLog
from src.repositories.DbRepository import DbRepository
from src.models.trainer import Trainer
from src.shemas.trainer_shemas import TrainerDto
from src.shemas.user_shemas import ClientListItemDto, UserFullInfoDto, UserWithTrainerDto


class UserService:
	def __init__(self, Repository: DbRepository):
		self.db = Repository

	@staticmethod
	def _to_utc(dt: datetime | None) -> datetime | None:
		if dt is None:
			return None
		if dt.tzinfo is None:
			return dt.replace(tzinfo=timezone.utc)
		return dt.astimezone(timezone.utc)

	@classmethod
	def _subscription_days_left(cls, subscription_end_at: datetime | None) -> int | None:
		end_at = cls._to_utc(subscription_end_at)
		if end_at is None:
			return None

		now = datetime.now(timezone.utc)
		remaining_seconds = (end_at - now).total_seconds()
		if remaining_seconds <= 0:
			return 0
		return int(math.ceil(remaining_seconds / 86400))

	@classmethod
	def _extend_subscription_end_at(
		cls,
		subscription_end_at: datetime | None,
		months: int,
	) -> datetime:
		now = datetime.now(timezone.utc)
		end_at = cls._to_utc(subscription_end_at)
		base = now if end_at is None or end_at <= now else end_at
		return (base + timedelta(days=months * 30)).replace(tzinfo=None)

	@staticmethod
	def _build_trainer_dto(trainer: Trainer | None) -> TrainerDto | None:
		if trainer is None:
			return None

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

	async def get_user_with_trainer(self, user_id: int) -> UserWithTrainerDto:
		user = await self.db.users.get_item(user_id)
		if user is None:
			raise ValueError("User not found")

		client = await self.db.clients.get_item(user.id)
		subscription_end_at = client.subscription_end_at if client else None
		subscription_days_left = self._subscription_days_left(subscription_end_at)

		trainer_dto: TrainerDto | None = None
		if client is not None and client.trainer_id is not None:
			trainer = await self.db.trainers.get_item(client.trainer_id)
			trainer_dto = self._build_trainer_dto(trainer)

		return UserWithTrainerDto(
			id=user.id,
			email=user.login,
			first_name=user.first_name,
			last_name=user.last_name,
			phone=client.phone if client else None,
			subscription_end_at=subscription_end_at,
			registered_at=client.registered_at if client else None,
			subscription_days_left=subscription_days_left,
			trainer=trainer_dto,
		)

	async def get_users_paginated(self, skip: int = 0, limit: int = 10) -> list[UserFullInfoDto]:
		clients = await self.db.clients.get_list(skip=skip, limit=limit)
		result: list[UserFullInfoDto] = []

		for client in clients:
			result.append(await self.get_user_full_info(client.user_id))

		return result

	async def get_user_full_info(self, user_id: int) -> UserFullInfoDto:
		user = await self.db.users.get_item(user_id)
		if user is None:
			raise ValueError("User not found")

		client = await self.db.clients.get_item(user.id)
		subscription_end_at = client.subscription_end_at if client else None
		trainer = None
		if client is not None and client.trainer_id is not None:
			trainer = await self.db.trainers.get_item(client.trainer_id)

		trainer_full_name = None
		if trainer is not None and trainer.user is not None:
			trainer_full_name = f"{trainer.user.first_name} {trainer.user.last_name}".strip() or None

		return UserFullInfoDto(
			id=user.id,
			email=user.login,
			first_name=user.first_name,
			last_name=user.last_name,
			phone=client.phone if client else None,
			subscription_end_at=subscription_end_at,
			trainer_full_name=trainer_full_name,
		)

	async def update_user_full_info(self, data: UserFullInfoDto) -> UserFullInfoDto:
		try:
			user = await self.db.users.get_item(data.id)
			if user is None:
				raise ValueError("User not found")

			existing_user = await self.db.users.get_by_login(data.email)
			if existing_user is not None and existing_user.id != user.id:
				raise ValueError("Email already exists")

			user.login = data.email
			user.first_name = data.first_name
			user.last_name = data.last_name

			client = await self.db.clients.get_item(user.id)
			if client is not None:
				if data.phone is not None:
					client.phone = data.phone

				if data.subscription_end_at is not None:
					normalized_end_at = self._to_utc(data.subscription_end_at)
					client.subscription_end_at = (
						normalized_end_at.replace(tzinfo=None)
						if normalized_end_at is not None
						else None
					)

			await self.db.save()
			return await self.get_user_full_info(user.id)
		except SQLAlchemyError:
			await self.db.rollback()
			raise
		except Exception:
			await self.db.rollback()
			raise

	async def extend_subscription(self, user_id: int, months: int) -> UserWithTrainerDto:
		try:
			client = await self.db.clients.get_item(user_id)
			if client is None:
				raise ValueError("Client not found")

			client.subscription_end_at = self._extend_subscription_end_at(
				client.subscription_end_at,
				months,
			)
			await self.db.action_logs.create(
				ActionLog(
					user_id=user_id,
					action="продление подписки",
					details=f"Для пользователя {user_id} продлен абонемент на {months} месяцев",
				)
			)
			await self.db.save()
			return await self.get_user_with_trainer(user_id)
		except SQLAlchemyError:
			await self.db.rollback()
			raise
		except Exception:
			await self.db.rollback()
			raise

	async def get_all_clients(self) -> list[ClientListItemDto]:
		clients = await self.db.clients.get_list()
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

