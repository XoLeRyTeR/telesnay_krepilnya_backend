# repositories/db_repository.py
from sqlalchemy.ext.asyncio import AsyncSession
from src.repositories.UserRepository import UserRepository
from src.repositories.TrainerRepository import TrainerRepository
from src.repositories.TrainerRequestRepository import TrainerRequestRepository
from src.repositories.AdminRepository import AdminRepository
from src.repositories.ClientRepository import ClientRepository
from src.repositories.TrainingRepository import TrainingRepository
from src.repositories.TariffRepository import TariffRepository
from src.repositories.ActionLogRepository import ActionLogRepository
import logging

logger = logging.getLogger(__name__)

class DbRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
        self._users = None
        self._trainers = None
        self._trainer_requests = None
        self._admins = None
        self._client = None
        self._trainings = None
        self._tariffs = None
        self._action_logs = None

    @property
    def users(self):
        if not self._users:
            self._users = UserRepository(self.session)
        return self._users

    @property
    def clients(self):
        if not self._client:
            self._client = ClientRepository(self.session)
        return self._client

    @property
    def trainers(self):
        if not self._trainers:
            self._trainers = TrainerRepository(self.session)
        return self._trainers

    @property
    def trainer_requests(self):
        if not self._trainer_requests:
            self._trainer_requests = TrainerRequestRepository(self.session)
        return self._trainer_requests

    @property
    def trainings(self):
        if not self._trainings:
            self._trainings = TrainingRepository(self.session)
        return self._trainings

    @property
    def tariffs(self):
        if not self._tariffs:
            self._tariffs = TariffRepository(self.session)
        return self._tariffs

    @property
    def action_logs(self):
        if not self._action_logs:
            self._action_logs = ActionLogRepository(self.session)
        return self._action_logs

    @property
    def admins(self):
        if not self._admins:
            self._admins = AdminRepository(self.session)
        return self._admins

    async def flush(self):
        await self.session.flush()

    async def save(self):
        try:
            await self.session.commit()
        except Exception:
            logger.exception("Database commit failed")
            raise


    async def rollback(self):
        await self.session.rollback()