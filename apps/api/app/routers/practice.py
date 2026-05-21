from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.schemas.common import (
    PracticeAnalysis,
    PracticeSubmitPayload,
    PracticeSubmitResponse,
    UserProfile,
)
from app.services.data_store import store

router = APIRouter(prefix="/practice", tags=["practice"])


@router.post("/submit", response_model=PracticeSubmitResponse)
def submit_answers(
    payload: PracticeSubmitPayload,
    user: UserProfile = Depends(get_current_user),
) -> PracticeSubmitResponse:
    return PracticeSubmitResponse(
        **store.submit_answers(user.id, payload.model_dump()["answers"])
    )


@router.get("/analysis/{question_id}", response_model=PracticeAnalysis)
def get_analysis(
    question_id: int,
    _user: UserProfile = Depends(get_current_user),
) -> PracticeAnalysis:
    return PracticeAnalysis(**store.get_analysis(question_id))
