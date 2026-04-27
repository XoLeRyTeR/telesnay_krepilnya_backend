# repositories/trainer_repository.py
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.repositories.IRepository import IRepository
from src.models.trainer import Trainer


class TrainerRepository(IRepository[Trainer]):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self) -> List[Trainer]:
        result = await self.session.execute(
            select(Trainer).options(selectinload(Trainer.user))
        )
        return list(result.scalars().all())

    async def get_item(self, id: int) -> Trainer | None:
        result = await self.session.execute(
            select(Trainer)
            .options(selectinload(Trainer.user))
            .where(Trainer.user_id == id)
        )
        return result.scalar_one_or_none()

    async def create(self, item: Trainer) -> None:
        self.session.add(item)

    async def get_by_phone(self, phone: str) -> Trainer | None:
        result = await self.session.execute(
            select(Trainer)
            .options(selectinload(Trainer.user))
            .where(Trainer.phone == phone)
        )
        return result.scalar_one_or_none()

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)