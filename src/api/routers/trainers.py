from fastapi import APIRouter, Depends, HTTPException, status
import logging

from src.api.dependencies.services import (
    get_trainer_service,
    get_current_user,
    get_request_trainer_service,
    get_training_service,
)
from src.services.RequestTrainerService import RequestTrainerService
from src.services.TrainingService import TrainingService
from src.services.TrainerService import TrainerService
from src.shemas.trainer_request_shemas import (
    TrainerProcessingRequestDto,
    UpdateTrainerRequestStatus,
)
from src.shemas.training_shemas import CreateTrainingRequest
from src.shemas.trainer_shemas import CreateTrainerRequest, TrainerDto, UpdateTrainerRequest
from src.shemas.user_shemas import ClientListItemDto

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/all_trainers", response_model=list[TrainerDto])
async def get_all_trainers(
    trainer_service: TrainerService = Depends(get_trainer_service),
    _current_user: dict = Depends(get_current_user),
):
    try:
        return await trainer_service.get_all_trainers()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.get("/trainer/all", response_model=list[TrainerDto])
async def get_all_trainers_admin(
    trainer_service: TrainerService = Depends(get_trainer_service),
    _current_user: dict = Depends(get_current_user),
):
    if _current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await trainer_service.get_all_trainers()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post("/trainer/create", response_model=TrainerDto)
async def create_trainer(
    data: CreateTrainerRequest,
    _current_user: dict = Depends(get_current_user),
    trainer_service: TrainerService = Depends(get_trainer_service),
):
    if _current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await trainer_service.create_trainer(data)
    except ValueError as e:
        msg = str(e)
        if msg in {"Login already exists", "Phone already exists"}:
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


@router.put("/trainer/update/{trainer_id}", response_model=TrainerDto)
async def update_trainer(
    trainer_id: int,
    data: UpdateTrainerRequest,
    _current_user: dict = Depends(get_current_user),
    trainer_service: TrainerService = Depends(get_trainer_service),
):
    if _current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await trainer_service.update_trainer(trainer_id, data)
    except ValueError as e:
        msg = str(e)
        if msg == "Trainer not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=msg,
            )
        if msg in {"Login already exists", "Phone already exists"}:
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


@router.get("/trainer/requests/processing", response_model=list[TrainerProcessingRequestDto])
async def get_processing_trainer_requests(
    _current_user: dict = Depends(get_current_user),
    request_trainer_service: RequestTrainerService = Depends(get_request_trainer_service),
):
    if _current_user.get("role") != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await request_trainer_service.get_processing_requests_for_trainer(
            _current_user["id"]
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post("/trainer/requests/status")
async def update_trainer_request_status(
    data: UpdateTrainerRequestStatus,
    _current_user: dict = Depends(get_current_user),
    request_trainer_service: RequestTrainerService = Depends(get_request_trainer_service),
):
    if _current_user.get("role") != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await request_trainer_service.change_request_status(
            trainer_id=_current_user["id"],
            request_id=data.request_id,
            new_status=data.status,
        )
    except ValueError as e:
        status_code = status.HTTP_404_NOT_FOUND if str(e) == "Request not found" else status.HTTP_400_BAD_REQUEST
        raise HTTPException(
            status_code=status_code,
            detail=str(e),
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post("/trainer/trainings")
async def create_training(
    data: CreateTrainingRequest,
    _current_user: dict = Depends(get_current_user),
    training_service: TrainingService = Depends(get_training_service),
):
    if _current_user.get("role") != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )


    try:
        await training_service.create_training(
            trainer_id=_current_user["id"],
            data=data,
        )
        return {"ok": True}
    except ValueError as e:
        logger.warning(
            "Create training rejected: trainer_id=%s client_id=%s reason=%s",
            _current_user.get("id"),
            data.client_id,
            str(e),
        )
        status_code = status.HTTP_404_NOT_FOUND if str(e) in {"Trainer not found", "Client not found"} else status.HTTP_400_BAD_REQUEST
        raise HTTPException(
            status_code=status_code,
            detail=str(e),
        )
    except Exception:
        logger.exception(
            "Create training failed: trainer_id=%s client_id=%s date=%s duration=%s",
            _current_user.get("id"),
            data.client_id,
            data.date,
            data.duration_minutes,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.get("/trainer/clients", response_model=list[ClientListItemDto])
async def get_trainer_clients(
    _current_user: dict = Depends(get_current_user),
    trainer_service: TrainerService = Depends(get_trainer_service),
):
    if _current_user.get("role") != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await trainer_service.get_clients_for_trainer(_current_user["id"])
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


