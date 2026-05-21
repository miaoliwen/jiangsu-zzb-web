from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.schemas.common import AiGeneratePayload, AiQuestionDraft, AiRecommendationOut, UserProfile
from app.services.ai_service import ai_service
from app.services.data_store import store

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/generate", response_model=list[AiQuestionDraft])
async def generate_questions(
    payload: AiGeneratePayload,
    user: UserProfile = Depends(get_current_user),
) -> list[AiQuestionDraft]:
    return await ai_service.generate_questions(payload, user)


@router.get("/recommend", response_model=AiRecommendationOut)
async def get_recommendation(user: UserProfile = Depends(get_current_user)) -> AiRecommendationOut:
    return await ai_service.recommend_practice(
        user=user,
        wrong_questions=store.get_wrong_questions(user.id),
        progress=store.progress_stats(user.id),
    )
