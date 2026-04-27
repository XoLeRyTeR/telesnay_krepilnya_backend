from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
import logging

from src.api.dependencies.services import (
    get_current_user,
    get_request_trainer_service,
    get_user_service,
)
from src.services.RequestTrainerService import RequestTrainerService
from src.services.UserService import UserService
from src.shemas.trainer_request_shemas import CreateTrainerRequest
from src.shemas.user_shemas import UserFullInfoDto, UserWithTrainerDto

router = APIRouter(prefix="/user")
logger = logging.getLogger(__name__)


@router.get("/me", response_model=UserWithTrainerDto)
async def get_me(
    _current_user: dict = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    try:
        return await user_service.get_user_with_trainer(_current_user["id"])
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post("/trainer-requests")
async def create_trainer_request(
    data: CreateTrainerRequest,
    _current_user: dict = Depends(get_current_user),
    request_trainer_service: RequestTrainerService = Depends(get_request_trainer_service),
):
    logger.info(
        "Create trainer request: user_id=%s trainer_id=%s message_len=%s",
        _current_user.get("id"),
        data.trainer_id,
        len(data.message),
    )
    try:
        return await request_trainer_service.create_request(_current_user["id"], data)
    except ValueError as e:
        logger.warning(
            "Create trainer request rejected: user_id=%s trainer_id=%s reason=%s",
            _current_user.get("id"),
            data.trainer_id,
            str(e),
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception:
        logger.exception(
            "Create trainer request failed: user_id=%s trainer_id=%s",
            _current_user.get("id"),
            data.trainer_id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post("/extend-subscription", response_model=UserWithTrainerDto)
async def extend_subscription(
    months: int = Body(..., gt=0),
    _current_user: dict = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    try:
        return await user_service.extend_subscription(_current_user["id"], months)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.get("/all", response_model=list[UserFullInfoDto])
async def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    _current_user: dict = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    if _current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await user_service.get_users_paginated(skip=skip, limit=limit)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.put("/update", response_model=UserFullInfoDto)
async def update_user(
    data: UserFullInfoDto,
    _current_user: dict = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    if _current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await user_service.update_user_full_info(data)
    except ValueError as e:
        msg = str(e)
        if msg == "User not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=msg,
            )
        if msg == "Email already exists":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=msg,
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=msg,
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


