from __future__ import annotations

from typing import Callable

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.dependencies import get_db
from app.models.oauth_access_token import OAuthAccessToken
from app.services.oauth_service import validate_access_token

_bearer = HTTPBearer(auto_error=False)


async def get_oauth_token(
    credentials: HTTPAuthorizationCredentials | None = Security(_bearer),
    db=Depends(get_db),
) -> OAuthAccessToken:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return await validate_access_token(db, credentials.credentials)


def require_scope(*scopes: str) -> Callable:
    async def _check(token: OAuthAccessToken = Depends(get_oauth_token)) -> OAuthAccessToken:
        token_scopes = set(token.scopes or [])
        for scope in scopes:
            if scope not in token_scopes:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Missing required scope: {scope}",
                )
        return token

    return _check
