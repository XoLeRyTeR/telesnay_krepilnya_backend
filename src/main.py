from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request
import logging

from src.api.routers.auth import router as auth_router
from src.api.routers.action_logs import router as action_logs_router
from src.api.routers.shared import router as shared_router
from src.api.routers.tariffs import router as tariffs_router
from src.api.routers.trainers import router as trainers_router
from src.api.routers.user import router as user_router
from fastapi.middleware.cors import CORSMiddleware
from src.db.database import AsyncSessionLocal
from src.services.DevSeedService import seed_dev_users_if_needed

app = FastAPI(title="Telesnay Krepilnya Backend",debug=True)
logger = logging.getLogger("uvicorn.error")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],  # Разрешаем запросы с этого домена
    allow_methods=["*"],  # Разрешаем все HTTP методы
    allow_headers=["*"],  # Разрешаем все заголовки
    allow_credentials=True,  # Разрешаем отправку куки и авторизационных данных
)

app.include_router(auth_router)
app.include_router(action_logs_router)
app.include_router(shared_router)
app.include_router(tariffs_router)
app.include_router(trainers_router)
app.include_router(user_router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    payload = await request.body()
    logger.warning(
        "Request validation failed: path=%s errors=%s body=%s",
        request.url.path,
        exc.errors(),
        payload.decode("utf-8", errors="replace"),
    )
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


@app.on_event("startup")
async def startup_seed_dev_users() -> None:
    async with AsyncSessionLocal() as session:
        await seed_dev_users_if_needed(session)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
