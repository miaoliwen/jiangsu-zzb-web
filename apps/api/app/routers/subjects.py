from fastapi import APIRouter

from app.schemas.common import SubjectDetailOut, SubjectOut
from app.services.data_store import store

router = APIRouter(prefix="/subjects", tags=["subjects"])


@router.get("", response_model=list[SubjectOut])
def get_subjects() -> list[SubjectOut]:
    return [SubjectOut(**subject) for subject in store.get_subjects()]


@router.get("/{slug}", response_model=SubjectDetailOut)
def get_subject_detail(slug: str) -> SubjectDetailOut:
    detail = store.get_subject_detail(slug)
    return SubjectDetailOut(**detail)

