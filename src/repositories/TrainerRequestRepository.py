from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.models.trainer_request import TrainerRequest
from src.models.user import User
from src.repositories.IRepository import IRepository


class TrainerRequestRepository(IRepository[TrainerRequest]):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self) -> List[TrainerRequest]:
        result = await self.session.execute(select(TrainerRequest))
        return list(result.scalars().all())

    async def get_item(self, id: int) -> TrainerRequest | None:
        return await self.session.get(TrainerRequest, id)

    async def create(self, item: TrainerRequest) -> None:
        self.session.add(item)

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)

    async def get_processing_for_trainer(self, trainer_id: int) -> List[TrainerRequest]:
        result = await self.session.execute(
            select(TrainerRequest)
            .options(joinedload(TrainerRequest.user).joinedload(User.client))
            .where(
                TrainerRequest.trainer_id == trainer_id,
                TrainerRequest.status == "processing",
            )
            .order_by(TrainerRequest.requested_at.desc())
        )
        return list(result.т.all())
