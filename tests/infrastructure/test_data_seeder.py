from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from src.models.admin import Admin
from src.models.client import Client
from src.models.trainer import Trainer
from src.models.user import User
from src.services.AuthService import AuthService


@dataclass(frozen=True)
class SeededUser:
    id: int
    login: str
    role: str


class TestDataSeeder:
    @staticmethod
    async def seed_user(
        session: AsyncSession,
        *,
        login: str,
        password: str,
        first_name: str,
        last_name: str,
        role: str,
        phone: str | None = None,
    ) -> SeededUser:
        user = User(
            login=login,
            password_hash=AuthService._hash_password(password),
            first_name=first_name,
            last_name=last_name,
            role=role,
        )
        session.add(user)
        await session.flush()

        if role == "admin":
            session.add(Admin(user_id=user.id))
        elif role == "client":
            session.add(
                Client(
                    user_id=user.id,
                    phone=phone or f"+380000{user.id:06d}",
                    subscription_end_at=datetime.utcnow() + timedelta(days=30),
                )
            )
        elif role == "trainer":
            session.add(
                Trainer(
                    user_id=user.id,
                    phone=phone or f"+380100{user.id:06d}",
                    photo_base64=None,
                    specialization="General",
                    experience_years=2,
                    bio="Test trainer",
                    achievements="-",
                    rating=4.8,
                )
            )
        else:
            raise ValueError("Unsupported role")

        await session.commit()
        return SeededUser(id=user.id, login=user.login, role=user.role)

