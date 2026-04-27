from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies.services import get_current_user, get_tariff_service
from src.services.TariffService import TariffService
from src.shemas.tariff_shemas import TariffsDto


router = APIRouter(prefix="/tariffs")


@router.get("", response_model=TariffsDto)
async def get_tariffs(
    _current_user: dict = Depends(get_current_user),
    tariff_service: TariffService = Depends(get_tariff_service),
):
    try:
        return await tariff_service.get_tariffs()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.put("", response_model=TariffsDto)
async def update_tariffs(
    data: TariffsDto,
    _current_user: dict = Depends(get_current_user),
    tariff_service: TariffService = Depends(get_tariff_service),
):
    if _current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    try:
        return await tariff_service.update_tariffs(data)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )

