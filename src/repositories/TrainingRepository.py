from typing import List

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.training import Training
from src.repositories.IRepository import IRepository


class TrainingRepository(IRepository[Training]):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self) -> List[Training]:
        result = await self.session.execute(select(Training))
        return list(result.scalars().all())

    async def get_item(self, id: int) -> Training | None:
        return await self.session.get(Training, id)

    async def create(self, item: Training) -> None:
        self.session.add(item)

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)

    async def count_for_client(self, client_id: int) -> int:
        result = await self.session.execute(
            select(func.count(Training.id)).where(Training.client_id == client_id)
        )
        count = result.scalar_one()
        return int(count)

    async def get_by_trainer_id(self, trainer_id: int) -> List[Training]:
        result = await self.session.execute(
            select(Training)
            .where(Training.trainer_id == trainer_id)
            .order_by(Training.scheduled_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_client_id(self, client_id: int) -> List[Training]:
        result = await self.session.execute(
            select(Training)
            .where(Training.client_id == client_id)
            .order_by(Training.scheduled_at.desc())
        )
        return list(result.scalars().all())

