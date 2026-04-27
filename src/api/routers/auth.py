from fastapi import Depends
from src.shemas.auth_shemas import RegisterRequest, LoginRequest
from src.services.AuthService import AuthService
from src.api.dependencies.services import get_auth_service, get_current_user
from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/auth")


@router.post("/register")
async def register(data: RegisterRequest, auth_service: AuthService = Depends(get_auth_service)):
    try:
        await auth_service.register(data)
        return {"ok": True}
    except ValueError as e:
        msg = str(e)
        if msg == "Login already exists":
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


@router.post("/login")
async def login(
    data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    try:
        return await auth_service.login(
            data
        )
    except ValueError as e:
        msg = str(e)
        if msg == "Invalid login or password":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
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

@router.get("/me")
async def me(
    current_user: dict = Depends(get_current_user),
):
    return current_user
