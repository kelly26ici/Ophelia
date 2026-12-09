import asyncio

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient
from pydantic import BaseModel, EmailStr, Field

from ophelia.config import Settings

_bearer = HTTPBearer(auto_error=False)


class AuthenticatedUser(BaseModel):
    user_id: str = Field(min_length=1)
    email: EmailStr | None = None
    name: str | None = None


class TokenVerifier:
    def __init__(self, settings: Settings) -> None:
        self._auth = settings.auth
        self._jwks = PyJWKClient(str(settings.auth.jwks_url), cache_keys=True)

    def verify_sync(self, token: str) -> AuthenticatedUser:
        signing_key = self._jwks.get_signing_key_from_jwt(token)
        options = {
            "verify_aud": self._auth.audience is not None,
            "verify_iss": self._auth.issuer is not None,
        }
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=self._auth.algorithms,
            audience=self._auth.audience,
            issuer=self._auth.issuer,
            options=options,
        )
        sub = payload.get("sub")
        if not isinstance(sub, str) or not sub:
            raise jwt.InvalidTokenError("Missing subject")
        return AuthenticatedUser(
            user_id=sub,
            email=payload.get("email"),
            name=payload.get("name"),
        )

    async def verify(self, token: str) -> AuthenticatedUser:
        return await asyncio.to_thread(self.verify_sync, token)


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> AuthenticatedUser:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return await request.app.state.verifier.verify(credentials.credentials)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
