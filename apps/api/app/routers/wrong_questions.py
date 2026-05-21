from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.schemas.common import UserProfile, WrongQuestionOut
from app.services.data_store import store

router = APIRouter(prefix="/wrong-questions", tags=["wrong-questions"])


@router.get("", response_model=list[WrongQuestionOut])
def get_wrong_questions(
    user: UserProfile = Depends(get_current_user),
) -> list[WrongQuestionOut]:
    return [WrongQuestionOut(**item) for item in store.get_wrong_questions(user.id)]

