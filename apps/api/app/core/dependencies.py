from fastapi import Cookie, Depends, Header, HTTPException

from app.schemas.common import UserProfile
from app.services.data_store import store


def _extract_token(
    authorization: str | None = Header(default=None),
    dg_token: str | None = Cookie(default=None),
) -> str:
    if authorization:
        parts = authorization.strip().split()
        if len(parts) == 2 and parts[0].lower() == "bearer" and parts[1]:
            return parts[1]
    if dg_token:
        return dg_token
    raise HTTPException(status_code=401, detail="未登录")


def get_current_user(token: str = Depends(_extract_token)) -> UserProfile:
    payload = store.decode_token(token)
    return UserProfile(
        id=int(payload["sub"]),
        name=payload["name"],
        email=payload["email"],
        role=payload["role"],
    )


def require_admin(user: UserProfile = Depends(get_current_user)) -> UserProfile:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return user
