from sqlalchemy.exc import SQLAlchemyError
import logging

from src.models.action_log import ActionLog
from src.models.trainer_request import TrainerRequest
from src.repositories.DbRepository import DbRepository
from src.shemas.trainer_request_shemas import (
	CreateTrainerRequest,
	TrainerProcessingRequestDto,
)

logger = logging.getLogger(__name__)


class RequestTrainerService:
	def __init__(self, Repository: DbRepository):
		self.db = Repository

	async def create_request(self, user_id: int, data: CreateTrainerRequest) -> dict:
		try:
			logger.info(
				"Creating trainer request: user_id=%s trainer_id=%s message_len=%s",
				user_id,
				data.trainer_id,
				len(data.message),
			)

			user = await self.db.users.get_item(user_id)
			if user is None:
				logger.warning("Trainer request user not found: user_id=%s", user_id)
				raise ValueError("User not found")

			trainer = await self.db.trainers.get_item(data.trainer_id)
			if trainer is None:
				logger.warning("Trainer request trainer not found: trainer_id=%s", data.trainer_id)
				raise ValueError("Trainer not found")

			if data.trainer_id == user_id:
				logger.warning("Trainer request self-target blocked: user_id=%s", user_id)
				raise ValueError("Cannot create request to yourself")

			request = TrainerRequest(
				trainer_id=data.trainer_id,
				user_id=user_id,
				message=data.message.strip(),
				status="processing",
			)
			await self.db.trainer_requests.create(request)
			await self.db.save()
			logger.info(
				"Trainer request created successfully: user_id=%s trainer_id=%s",
				user_id,
				data.trainer_id,
			)
			return {"ok": True}
		except SQLAlchemyError:
			logger.exception(
				"Trainer request SQLAlchemy error: user_id=%s trainer_id=%s",
				user_id,
				data.trainer_id,
			)
			await self.db.rollback()
			raise
		except Exception:
			logger.exception(
				"Trainer request unexpected error: user_id=%s trainer_id=%s",
				user_id,
				data.trainer_id,
			)
			await self.db.rollback()
			raise

	async def get_processing_requests_for_trainer(self, trainer_id: int) -> list[TrainerProcessingRequestDto]:
		requests = await self.db.trainer_requests.get_processing_for_trainer(trainer_id)

		result: list[TrainerProcessingRequestDto] = []
		for request in requests:
			full_name = f"{request.user.first_name} {request.user.last_name}".strip()
			phone = request.user.client.phone if request.user.client else ""
			result.append(
				TrainerProcessingRequestDto(
					id=request.id,
					created_at=request.requested_at.strftime("%d-%m-%Y"),
					message=request.message,
					client_full_name=full_name,
					email=request.user.login,
					phone=phone,
				)
			)

		return result

	async def change_request_status(self, trainer_id: int, request_id: int, new_status: str) -> dict:
		try:
			request = await self.db.trainer_requests.get_item(request_id)
			if request is None or request.trainer_id != trainer_id:
				raise ValueError("Request not found")

			if request.status != "processing":
				raise ValueError("Request status already processed")

			if new_status == "accepted":
				client = await self.db.clients.get_item(request.user_id)
				if client is None:
					raise ValueError("Client not found")
				client.trainer_id = trainer_id
				await self.db.action_logs.create(
					ActionLog(
						user_id=request.user_id,
						action="назначение тренера",
						details=f"Для пользователя {request.user_id} назначен тренер {trainer_id}",
					)
				)

			request.status = new_status
			await self.db.save()
			return {"ok": True, "id": request.id, "status": request.status}
		except SQLAlchemyError:
			await self.db.rollback()
			raise
		except Exception:
			await self.db.rollback()
			raise
