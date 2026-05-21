from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.common import PracticeOverviewPractice, UserProfile
from app.services.data_store import store

router = APIRouter(tags=["questions"])


@router.get("/questions", response_model=PracticeOverviewPractice)
def get_questions(
    subject: int | None = Query(default=None),
    chapter: int | None = Query(default=None),
    question: int | None = Query(default=None),
    user: UserProfile = Depends(get_current_user),
) -> PracticeOverviewPractice:
    return PracticeOverviewPractice(
        **store.get_practice_overview(
            subject,
            chapter,
            question,
            include_answers=False,
        )
    )
