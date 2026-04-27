import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies.services import get_action_log_service, get_current_user
from src.services.ActionLogService import ActionLogService
from src.shemas.action_log_shemas import ActionLogDto


router = APIRouter(prefix="/action-logs")
logger = logging.getLogger(__name__)


@router.get("", response_model=list[ActionLogDto])
async def get_all_action_logs(
    skip: int = Query(0, ge=0),
    limit: int | None = Query(None, ge=1, le=100),
    _current_user: dict = Depends(get_current_user),
    action_log_service: ActionLogService = Depends(get_action_log_service),
):
    if _current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await action_log_service.get_all_logs(skip=skip, limit=limit)
    except Exception:
        logger.exception("Get action logs failed: user_id=%s", _current_user.get("id"))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )

