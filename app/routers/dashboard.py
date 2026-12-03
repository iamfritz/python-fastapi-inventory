from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.dashboard import DashboardStats
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_stats(
    low_stock_threshold: int = Query(default=10, ge=0),
    db: Session = Depends(get_db),
):
    return dashboard_service.get_dashboard_stats(
        db,
        low_stock_threshold=low_stock_threshold,
    )