from fastapi import APIRouter, Depends

from app.core.dependencies import require_admin
from app.schemas.common import AdminOverview
from app.services.data_store import store

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/overview", response_model=AdminOverview)
def get_admin_overview() -> AdminOverview:
    return AdminOverview(**store.admin_overview())


@router.get("/subjects")
def admin_subjects() -> dict:
    return {"items": store.get_subjects()}


@router.get("/chapters")
def admin_chapters() -> dict:
    return {"items": store.chapters}


@router.get("/questions")
def admin_questions() -> dict:
    return {"items": store.questions}


@router.get("/papers")
def admin_papers() -> dict:
    return {"items": [{"id": 1, "name": "2025 江苏专转本计算机类真题"}]}


@router.get("/users")
def admin_users() -> dict:
    return {
        "items": [
            {k: v for k, v in user.items() if k not in {"password", "passwordHash"}}
            for user in store.users
        ]
    }


@router.get("/exam-config")
def admin_exam_config() -> dict:
    return store.exam_config()


@router.get("/ai/review")
def admin_ai_review() -> dict:
    return {
        "items": [
            {
                "id": 1,
                "title": "AI 生成数据库题",
                "status": "pending_review",
            }
        ]
    }
