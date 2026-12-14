from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from ...dependencies import DbSessionDep
from ..schemas.common import HealthCheckResponse

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "/",
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Проверить состояние сервиса и подключение к БД",
)
async def health_check(db: DbSessionDep) -> HealthCheckResponse | JSONResponse:
    """
    Проверить здоровье сервиса

    Проверяет:
    - Запущен ли сервис
    - Подключение к бд
    """
    # Простой запрос к БД
    try:
        await db.execute(text("SELECT 1"))
        return HealthCheckResponse(status="healthy", database="connected")
    except Exception:
        return JSONResponse(
    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
    content=HealthCheckResponse(status="unhealthy", database="disconnected").model_dump(),
)
