from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.tariff import Tariff
from src.repositories.IRepository import IRepository


class TariffRepository(IRepository[Tariff]):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self) -> List[Tariff]:
        result = await self.session.execute(select(Tariff).order_by(Tariff.duration_months))
        return list(result.scalars().all())

    async def get_item(self, id: int) -> Tariff | None:
        return await self.session.get(Tariff, id)

    async def get_by_duration_months(self, duration_months: int) -> Tariff | None:
        result = await self.session.execute(
            select(Tariff).where(Tariff.duration_months == duration_months)
        )
        return result.scalar_one_or_none()

    async def create(self, item: Tariff) -> None:
        self.session.add(item)

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)

