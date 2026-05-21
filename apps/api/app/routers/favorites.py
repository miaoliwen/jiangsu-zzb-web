from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.schemas.common import FavoriteQuestionOut, UserProfile
from app.services.data_store import store

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=list[FavoriteQuestionOut])
def get_favorites(
    user: UserProfile = Depends(get_current_user),
) -> list[FavoriteQuestionOut]:
    return [FavoriteQuestionOut(**item) for item in store.get_favorites(user.id)]

