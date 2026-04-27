import logging

from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies.services import get_current_user, get_training_service
from src.services.TrainingService import TrainingService
from src.shemas.training_shemas import TrainingListItemDto


router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/trainings", response_model=list[TrainingListItemDto])
async def get_trainings(
	_current_user: dict = Depends(get_current_user),
	training_service: TrainingService = Depends(get_training_service),
):
	role = _current_user.get("role")
	if role not in {"trainer", "client"}:
		raise HTTPException(
			status_code=status.HTTP_403_FORBIDDEN,
			detail="Access denied",
		)

	try:
		return await training_service.get_trainings_for_user(
			user_id=_current_user["id"],
			role=role,
		)
	except ValueError as e:
		raise HTTPException(
			status_code=status.HTTP_403_FORBIDDEN,
			detail=str(e),
		)
	except Exception:
		logger.exception(
			"Get trainings failed: user_id=%s role=%s",
			_current_user.get("id"),
			role,
		)
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail="Internal server error",
		)

