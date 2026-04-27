import base64
import os
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.admin import Admin
from src.models.client import Client
from src.models.trainer import Trainer
from src.models.user import User
from src.services.AuthService import AuthService


@dataclass(frozen=True)
class SeedUser:
    login: str
    password: str
    first_name: str
    last_name: str
    role: str
    phone: str | None = None
    photo_file: str | None = None
    specialization: str = "General fitness"
    experience_years: int = 1
    bio: str = "Demo trainer"
    achievements: str = "-"
    rating: float = 5.0


SEED_USERS: list[SeedUser] = [
            SeedUser("admin@demo.com", "Admin123!", "Admin", "Demo", "admin"),
    SeedUser(
        "jay.cutler@demo.com", "Trainer123!", "Jay", "Cutler", "trainer",
        photo_file="katler.png",
        specialization="Бодибилдинг",
        experience_years=20,
        bio="4-кратный победитель Mr. Olympia и тренер по соревновательному бодибилдингу.",
        achievements="Mr. Olympia: 2006-2007, 2009-2010",
        rating=5.0,
    ),
    SeedUser(
        "david.laid@demo.com", "Trainer123!", "David", "Laid", "trainer",
        photo_file="laid.png",
        specialization="Эстетика и гипертрофия",
        experience_years=9,
        bio="Специалист по трансформации тела и набору сухой мышечной массы.",
        achievements="Известный онлайн-наставник по фитнес-трансформациям",
        rating=4.9,
    ),
    SeedUser(
        "andrey.smaev@demo.com", "Trainer123!", "Andrey", "Smaev", "trainer",
        photo_file="smaev.png",
        specialization="Силовая подготовка и пауэрлифтинг",
        experience_years=12,
        bio="Тренер по силовым программам для среднего и продвинутого уровня.",
        achievements="Победитель и призер силовых турниров",
        rating=4.9,
    ),
    SeedUser(
            "spartak.benderov@demo.com", "Trainer123!", "Spartak", "Benderov", "trainer",
        photo_file="spartak.png",
        specialization="Функциональный тренинг",
        experience_years=8,
        bio="Тренер по развитию выносливости, мобильности и общей физической формы.",
        achievements="КМС по кикбоксингу",
        rating=4.8,
    ),
    SeedUser(
        "alina.volkova@demo.com", "Trainer123!", "Alina", "Volkova", "trainer",
        photo_file="woman.png",
        specialization="Женский фитнес",
        experience_years=6,
        bio="Тренер по женскому фитнесу, коррекции фигуры и безопасному снижению веса.",
        achievements="Куратор персональных программ для начинающих",
        rating=4.8,
    ),
    SeedUser("client1@demo.com", "Client123!", "Иван", "Петров", "client", phone="+380991112233"),
    SeedUser("client2@demo.com", "Client123!", "Мария", "Сидорова", "client", phone="+380992224466"),
    SeedUser("client3@demo.com", "Client123!", "Алексей", "Коваленко", "client", phone="+380993336699"),
    SeedUser("client4@demo.com", "Client123!", "Дмитрий", "Иванов", "client", phone="+380994447788"),
    SeedUser("client5@demo.com", "Client123!", "Ольга", "Смирнова", "client", phone="+380995559900"),
    SeedUser("client6@demo.com", "Client123!", "Андрей", "Кузнецов", "client", phone="+380996661122"),
    SeedUser("client7@demo.com", "Client123!", "Елена", "Попова", "client", phone="+380997773344"),
    SeedUser("client8@demo.com", "Client123!", "Сергей", "Васильев", "client", phone="+380998885566"),
    SeedUser("client9@demo.com", "Client123!", "Анна", "Новикова", "client", phone="+380999997788"),
    SeedUser("client10@demo.com", "Client123!", "Максим", "Фёдоров", "client", phone="+380990001122"),
    SeedUser("client11@demo.com", "Client123!", "Татьяна", "Морозова", "client", phone="+380991113344"),
    SeedUser("client12@demo.com", "Client123!", "Игорь", "Волков", "client", phone="+380992225566"),
    SeedUser("client13@demo.com", "Client123!", "Наталья", "Лебедева", "client", phone="+380993337788"),
]


PHOTOS_DIR = Path(__file__).resolve().parent.parent / "photos_seed"


def _phone_from_login(login: str) -> str:
    # Детерминированный телефон, чтобы не ловить unique-конфликт на повторных запусках.
    suffix = ''.join(ch for ch in login if ch.isalnum())[-10:].rjust(10, '0')
    return f"+380{suffix}"


def _photo_base64_from_file(filename: str | None) -> str | None:
    if not filename:
        return None

    photo_path = PHOTOS_DIR / filename
    if not photo_path.exists():
        return None

    return base64.b64encode(photo_path.read_bytes()).decode("ascii")


async def seed_dev_users(session: AsyncSession) -> dict:
    created_users = 0
    created_roles = 0

    for item in SEED_USERS:
        result = await session.execute(select(User).where(User.login == item.login))
        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                login=item.login,
                password_hash=AuthService._hash_password(item.password),
                first_name=item.first_name,
                last_name=item.last_name,
                role=item.role,
            )
            session.add(user)
            await session.flush()
            created_users += 1

        if item.role == "admin":
            role_result = await session.execute(select(Admin).where(Admin.user_id == user.id))
            if role_result.scalar_one_or_none() is None:
                session.add(Admin(user_id=user.id))
                created_roles += 1

        elif item.role == "trainer":
            role_result = await session.execute(select(Trainer).where(Trainer.user_id == user.id))
            trainer = role_result.scalar_one_or_none()
            if trainer is None:
                session.add(
                    Trainer(
                        user_id=user.id,
                        phone=item.phone or _phone_from_login(item.login),
                        photo_base64=_photo_base64_from_file(item.photo_file),
                        specialization=item.specialization,
                        experience_years=item.experience_years,
                        bio=item.bio,
                        achievements=item.achievements,
                        rating=item.rating,
                    )
                )
                created_roles += 1
            elif trainer.photo_base64 is None:
                trainer.photo_base64 = _photo_base64_from_file(item.photo_file)

        elif item.role == "client":
            role_result = await session.execute(select(Client).where(Client.user_id == user.id))
            if role_result.scalar_one_or_none() is None:
                session.add(
                    Client(
                        user_id=user.id,
                        phone=item.phone or _phone_from_login(item.login),
                        subscription_end_at = datetime.utcnow() + timedelta(days=30)
                    )
                )
                created_roles += 1

    await session.commit()
    return {"created_users": created_users, "created_roles": created_roles}


async def seed_dev_users_if_needed(session: AsyncSession) -> None:
    if os.getenv("APP_ENV", "").lower() != "dev":
        return

    await seed_dev_users(session)
