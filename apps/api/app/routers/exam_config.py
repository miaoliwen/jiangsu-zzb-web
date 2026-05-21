from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.schemas.common import ExamConfigOut, UserProfile
from app.services.data_store import store

router = APIRouter(prefix="/exam-config", tags=["exam-config"])


@router.get("", response_model=ExamConfigOut)
def get_exam_config(user: UserProfile = Depends(get_current_user)) -> ExamConfigOut:
    return ExamConfigOut(**store.exam_config())

