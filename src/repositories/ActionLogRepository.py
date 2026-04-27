from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.action_log import ActionLog
from src.repositories.IRepository import IRepository


class ActionLogRepository(IRepository[ActionLog]):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self, skip: int = 0, limit: int | None = None) -> List[ActionLog]:
        query = (
            select(ActionLog)
            .order_by(ActionLog.created_at.desc(), ActionLog.id.desc())
            .offset(skip)
        )
        if limit is not None:
            query = query.limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_item(self, id: int) -> ActionLog | None:
        return await self.session.get(ActionLog, id)

    async def create(self, item: ActionLog) -> None:
        self.session.add(item)

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)

