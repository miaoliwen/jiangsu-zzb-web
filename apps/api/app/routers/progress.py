from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.schemas.common import DashboardOverview, ProgressOverview, UserProfile
from app.services.data_store import store

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("/overview", response_model=DashboardOverview)
def get_dashboard_overview(
    user: UserProfile = Depends(get_current_user),
) -> DashboardOverview:
    return DashboardOverview(**store.dashboard_overview(user.id))


@router.get("/stats", response_model=ProgressOverview)
def get_progress_stats(
    user: UserProfile = Depends(get_current_user),
) -> ProgressOverview:
    return ProgressOverview(**store.progress_stats(user.id))

