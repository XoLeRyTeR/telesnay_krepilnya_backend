from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from src.repositories.DbRepository import DbRepository
from src.api.dependencies.db import get_uow
from src.services.AuthService import AuthService
from src.services.ActionLogService import ActionLogService
from src.services.RequestTrainerService import RequestTrainerService
from src.services.TariffService import TariffService
from src.services.TrainingService import TrainingService
from src.services.TrainerService import TrainerService
from src.services.UserService import UserService
from dotenv import load_dotenv
import os


bearer_scheme = HTTPBearer(auto_error=False)

def get_auth_service(
    uow: DbRepository = Depends(get_uow),
):
    load_dotenv()
    return AuthService(
        jwt_secret=os.getenv("JWT_SECRET"),
        jwt_algorithm = "HS256",
        jwt_exp_minutes = 60,
        Repository=uow,
    )


def get_trainer_service(
    uow: DbRepository = Depends(get_uow),
):
    return TrainerService(Repository=uow)


def get_request_trainer_service(
    uow: DbRepository = Depends(get_uow),
):
    return RequestTrainerService(Repository=uow)


def get_training_service(
    uow: DbRepository = Depends(get_uow),
):
    return TrainingService(Repository=uow)


def get_user_service(
    uow: DbRepository = Depends(get_uow),
):
    return UserService(Repository=uow)


def get_action_log_service(
    uow: DbRepository = Depends(get_uow),
):
    return ActionLogService(Repository=uow)


def get_tariff_service(
    uow: DbRepository = Depends(get_uow),
):
    return TariffService(Repository=uow)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
):
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )

    try:
        return await auth_service.get_me_by_token(credentials.credentials)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )

