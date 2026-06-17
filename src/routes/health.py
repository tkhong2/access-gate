from fastapi import APIRouter
from datetime import datetime, timezone
from src.models.schemas import HealthStatus

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthStatus)
def health_check():
    return HealthStatus(
        status="OK",
        service="access-gate",
        version="1.0.0",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
