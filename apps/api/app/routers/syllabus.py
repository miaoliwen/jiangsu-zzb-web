from fastapi import APIRouter

router = APIRouter(prefix="/syllabus", tags=["syllabus"])


@router.get("")
def get_syllabus_overview() -> dict:
    return {
        "items": [
            {"subject": "高等数学", "chapter": "导数与微分", "knowledgePointCount": 18},
            {"subject": "计算机类专业课", "chapter": "数据库基础", "knowledgePointCount": 24},
        ]
    }

