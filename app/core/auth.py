from fastapi import Header, HTTPException
from typing import Optional, List
import jwt  # PyJWT
from jwt import PyJWTError


class AuthUser:
    def __init__(self, sub: str, username: str, roles: List[str]):
        self.sub = sub
        self.username = username
        self.roles = roles


def get_current_user(
    authorization: Optional[str] = Header(default=None, alias="Authorization")
) -> AuthUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail={"error": {"code": "KA-AUTH-0001", "message": "Token missing or invalid"}},
        )

    token = authorization.split(" ", 1)[1]

    try:
        # ⚠️ Local dev: skip signature verification
        # Later: replace with Azure AD public key validation
        payload = jwt.decode(token, "dev-secret", algorithms=["HS256"], options={"verify_aud": False})

        sub = payload.get("sub") or payload.get("oid") or "unknown"
        username = (
            payload.get("preferred_username")
            or payload.get("upn")
            or payload.get("email")
            or "unknown"
        )
        roles = payload.get("roles") or payload.get("groups") or []

        return AuthUser(sub=sub, username=username, roles=roles)

    except PyJWTError:
        raise HTTPException(
            status_code=401,
            detail={"error": {"code": "KA-AUTH-0001", "message": "Token decode failed"}},
        )
