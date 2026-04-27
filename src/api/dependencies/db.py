from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.database import get_session
from src.repositories.DbRepository import DbRepository

async def get_uow(session: AsyncSession = Depends(get_session)):
    return DbRepository(session)