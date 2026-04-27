# src/services/AuthService.py
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Literal

import bcrypt
import jwt
from jwt import ExpiredSignatureError, InvalidTokenError

from sqlalchemy.exc import SQLAlchemyError

from src.repositories.DbRepository import DbRepository
from src.shemas.auth_shemas import RegisterRequest, LoginRequest
from src.models.action_log import ActionLog

from src.models.user import User

Role = Literal["client", "trainer", "admin"]


class AuthService:
    def __init__(
        self,
        jwt_secret: str,
        jwt_algorithm: str = "HS256",
        jwt_exp_minutes: int = 60,
        Repository: DbRepository | None = None
    ) -> None:
        self.jwt_secret = jwt_secret
        self.jwt_algorithm = jwt_algorithm
        self.jwt_exp_minutes = jwt_exp_minutes
        self.db = Repository

    async def register(self, data: RegisterRequest) -> bool:
        from src.models.client import Client

        try:
            existing_user = await self.db.users.get_by_login(data.login)
            if existing_user:
                raise ValueError("Login already exists")

            password_hash = self._hash_password(data.password)

            user = User(
                first_name=data.first_name,
                last_name=data.last_name,
                login=data.login,
                password_hash=password_hash,
                role="client",
            )
            await self.db.users.create(user)
            await self.db.flush()
            client = Client(
                phone=data.phone,
                user_id=user.id,
                subscription_end_at=None,
                registered_at=datetime.now(timezone.utc)
            )
            await self.db.clients.create(client)
            await self.db.action_logs.create(
                ActionLog(
                    user_id=user.id,
                    action="регистрация",
                    details=f"Пользователь {user.id} ({user.login}) зарегистрировался",
                )
            )
            await self.db.save()
            return True

        except ValueError:
            # Бизнес-ошибки пробрасываем наверх как есть
            await self.db.rollback()
            raise
        except Exception:
            # Любая неожиданная ошибка -> откат и проброс
            await self.db.rollback()
            raise

    async def login(self, data: LoginRequest) -> dict:
        try:
            user = await self.db.users.get_by_login(data.login)

            if not user:
                raise ValueError("Invalid login or password")

            if not self._verify_password(data.password, user.password_hash):
                raise ValueError("Invalid login or password")

            access_token = self._create_access_token(
                user_id=user.id,
                login=user.login,
                role=user.role,
            )
            await self.db.action_logs.create(
                ActionLog(
                    user_id=user.id,
                    action="логин",
                    details=f"Пользователь {user.id} ({user.login}) вошел в систему",
                )
            )
            await self.db.save()
            return {"access_token": access_token}
        except SQLAlchemyError:
            await self.db.rollback()
            raise
        except Exception:
            await self.db.rollback()
            raise

    async def get_me_by_token(self, token: str) -> dict:
        """
        Validate JWT and return current user payload for /me.
        Raises ValueError for any auth problem.
        """
        if not token:
            raise ValueError("Missing token")

        try:
            payload = jwt.decode(
                token,
                self.jwt_secret,
                algorithms=[self.jwt_algorithm],
            )
        except ExpiredSignatureError:
            raise ValueError("Token expired")
        except InvalidTokenError:
            raise ValueError("Invalid token")

        sub = payload.get("sub")
        if not sub:
            raise ValueError("Invalid token payload")

        try:
            user_id = int(sub)
        except (TypeError, ValueError):
            raise ValueError("Invalid token subject")

        user = await self.db.users.get_item(user_id)
        if not user:
            raise ValueError("User not found")


        return {
            "id": user.id,
            "email": user.login,
            "displayName":  user.first_name,
            "role": user.role,
        }

    @staticmethod
    def _hash_password(password: str) -> str:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    @staticmethod
    def _verify_password(password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )

    def _create_access_token(self, user_id: int, login: str, role: str) -> str:
        now = datetime.now(timezone.utc)
        exp = now + timedelta(minutes=self.jwt_exp_minutes)

        payload = {
            "sub": str(user_id),
            "login": login,
            "role": role,
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
        }

        return jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)
