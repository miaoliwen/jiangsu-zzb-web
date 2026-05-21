from fastapi import APIRouter, Depends, HTTPException, Response

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.schemas.common import (
    AuthPayload,
    AuthPublicKeyResponse,
    AuthResponse,
    AuthTransportPayload,
    RegisterPayload,
    RegisterTransportPayload,
    UserProfile,
)
from app.services.auth_crypto import decrypt_secret, public_key_payload
from app.services.data_store import store

router = APIRouter(prefix="/auth", tags=["auth"])


def _resolve_secret(raw_value: str | None, encrypted_value: str | None, key_id: str | None, label: str) -> str:
    if raw_value:
        return raw_value

    if not encrypted_value:
        raise HTTPException(status_code=400, detail=f"缺少{label}")

    try:
        return decrypt_secret(encrypted_value, key_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"{label}解密失败") from exc


@router.get("/public-key", response_model=AuthPublicKeyResponse)
def get_public_key() -> AuthPublicKeyResponse:
    return AuthPublicKeyResponse(**public_key_payload())


@router.post("/login", response_model=AuthResponse)
def login(payload: AuthTransportPayload, response: Response) -> AuthResponse:
    resolved = AuthPayload(
        email=_resolve_secret(payload.email, payload.encryptedEmail, payload.keyId, "邮箱"),
        password=_resolve_secret(payload.password, payload.encryptedPassword, payload.keyId, "密码"),
    )
    user = store.authenticate(str(resolved.email), resolved.password)
    token = store.create_token(user)
    cookie_max_age = int(60 * 60 * 24 * settings.jwt_expire_days)
    response.set_cookie(
        "dg_token",
        token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=cookie_max_age,
        path="/",
    )
    return AuthResponse(token=token, user=UserProfile(**user))


@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterTransportPayload, response: Response) -> AuthResponse:
    resolved = RegisterPayload(
        name=payload.name,
        email=_resolve_secret(payload.email, payload.encryptedEmail, payload.keyId, "邮箱"),
        password=_resolve_secret(payload.password, payload.encryptedPassword, payload.keyId, "密码"),
    )
    user = store.register(resolved.name, str(resolved.email), resolved.password)
    token = store.create_token(user)
    cookie_max_age = int(60 * 60 * 24 * settings.jwt_expire_days)
    response.set_cookie(
        "dg_token",
        token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=cookie_max_age,
        path="/",
    )
    return AuthResponse(token=token, user=UserProfile(**user))


@router.get("/me", response_model=UserProfile)
def me(user: UserProfile = Depends(get_current_user)) -> UserProfile:
    return user


@router.post("/logout")
def logout(response: Response) -> dict[str, str]:
    response.delete_cookie("dg_token")
    return {"status": "ok"}
