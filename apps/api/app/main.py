from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import admin, ai, auth, exam_config, favorites, practice, progress, questions, subjects, syllabus, wrong_questions
from app.services.data_store import store

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_origin,
        "http://localhost:3000",  # 支持 localhost
        "http://127.0.0.1:3000",  # 支持 127.0.0.1
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],  # 允许所有请求头
    expose_headers=["*"],  # 暴露所有响应头
)

app.include_router(auth.router)
app.include_router(subjects.router)
app.include_router(questions.router)
app.include_router(practice.router)
app.include_router(progress.router)
app.include_router(wrong_questions.router)
app.include_router(favorites.router)
app.include_router(exam_config.router)
app.include_router(admin.router)
app.include_router(ai.router)
app.include_router(syllabus.router)


@app.get("/health")
def health() -> dict[str, str]:
    payload = {"status": "ok"}
    payload.update(store.healthcheck())
    return payload
