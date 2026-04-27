# repositories/user_repository.py
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
import logging

from src.repositories.IRepository import IRepository

from src.models.user import User

logger = logging.getLogger(__name__)

class UserRepository(IRepository[User]):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self, skip: int = 0, limit: int | None = None) -> List[User]:
        stmt = select(User).order_by(User.id).offset(skip)
        if limit is not None:
            stmt = stmt.limit(limit)

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_item(self, id: int) -> User | None:
        return await self.session.get(User, id)

    async def create(self, item: User) -> None:
        self.session.add(item)

    async def delete(self, id: int) -> None:
        obj = await self.get_item(id)
        if obj:
            await self.session.delete(obj)

    async def get_by_login(self, login: str) -> User | None:
        try:
            result = await self.session.execute(
                select(User).where(User.login == login)
            )
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            logger.exception("SQLAlchemy error while fetching user by login='%s'", login)
            raise
        except Exception:
            logger.exception("Unexpected error while fetching user by login='%s'", login)
            raise