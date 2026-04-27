# repositories/client_repository.py
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.repositories.IRepository import IRepository
from src.models.client import Client


class ClientRepository(IRepository[Client]):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self, skip: int = 0, limit: int | None = None) -> List[Client]:
        stmt = select(Client).order_by(Client.user_id).offset(skip)
        if limit is not None:
            stmt = stmt.limit(limit)

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_item(self, id: int) -> Client | None:
        return await self.session.get(Client, id)

    async def get_by_trainer_id(self, trainer_id: int) -> List[Client]:
        result = await self.session.execute(
            select(Client).where(Client.trainer_id == trainer_id)
        )
        return list(result.scalars().all())

    async def create(self, item: Client) -> None:
        self.session.add(item)

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)