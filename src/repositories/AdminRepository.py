# repositories/admin_repository.py
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.repositories.IRepository import IRepository
from src.models.admin import Admin


class AdminRepository(IRepository[Admin]):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self) -> List[Admin]:
        result = await self.session.execute(select(Admin))
        return list(result.scalars().all())

    async def get_item(self, id: int) -> Admin | None:
        return await self.session.get(Admin, id)

    async def create(self, item: Admin) -> None:
        self.session.add(item)

    async def update(self, item: Admin) -> None:
        pass

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)