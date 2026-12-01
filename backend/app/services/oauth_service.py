from __future__ import annotations

import base64
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.oauth_access_token import OAuthAccessToken
from app.models.oauth_authorization_code import OAuthAuthorizationCode
from app.models.oauth_client import OAuthClient


def _hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def _verify_pkce(code_verifier: str, code_challenge: str) -> bool:
    computed = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode()).digest()
    ).rstrip(b"=").decode()
    return computed == code_challenge


async def get_client_by_client_id(db: AsyncSession, client_id: str) -> OAuthClient | None:
    result = await db.execute(select(OAuthClient).where(OAuthClient.client_id == client_id, OAuthClient.is_active.is_(True)))
    return result.scalar_one_or_none()


async def create_authorization_code(
    db: AsyncSession,
    client_id: uuid.UUID,
    user_id: uuid.UUID,
    scopes: list[str],
    code_challenge: str,
    code_challenge_method: str,
    redirect_uri: str,
) -> str:
    raw_code = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    auth_code = OAuthAuthorizationCode(
        code=raw_code,
        client_id=client_id,
        user_id=user_id,
        scopes=scopes,
        code_challenge=code_challenge,
        code_challenge_method=code_challenge_method,
        redirect_uri=redirect_uri,
        expires_at=expires_at,
    )
    db.add(auth_code)
    await db.commit()
    return raw_code


async def exchange_code(
    db: AsyncSession,
    code: str,
    code_verifier: str,
    redirect_uri: str,
) -> tuple[str, str]:
    result = await db.execute(select(OAuthAuthorizationCode).where(OAuthAuthorizationCode.code == code))
    auth_code = result.scalar_one_or_none()

    if not auth_code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid authorization code")
    if auth_code.used_at is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Authorization code already used")
    if auth_code.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Authorization code expired")
    if auth_code.redirect_uri != redirect_uri:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="redirect_uri mismatch")
    if not _verify_pkce(code_verifier, auth_code.code_challenge):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="PKCE verification failed")

    auth_code.used_at = datetime.now(timezone.utc)

    raw_access = secrets.token_urlsafe(48)
    raw_refresh = secrets.token_urlsafe(48)

    token = OAuthAccessToken(
        access_token_hash=_hash_token(raw_access),
        refresh_token_hash=_hash_token(raw_refresh),
        client_id=auth_code.client_id,
        user_id=auth_code.user_id,
        scopes=auth_code.scopes,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        refresh_expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )
    db.add(token)
    await db.commit()
    return raw_access, raw_refresh


async def refresh_access_token(db: AsyncSession, raw_refresh_token: str) -> tuple[str, str]:
    refresh_hash = _hash_token(raw_refresh_token)
    result = await db.execute(select(OAuthAccessToken).where(OAuthAccessToken.refresh_token_hash == refresh_hash))
    old_token = result.scalar_one_or_none()

    if not old_token or old_token.revoked_at is not None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    if old_token.refresh_expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired")

    old_token.revoked_at = datetime.now(timezone.utc)

    raw_access = secrets.token_urlsafe(48)
    raw_refresh = secrets.token_urlsafe(48)

    new_token = OAuthAccessToken(
        access_token_hash=_hash_token(raw_access),
        refresh_token_hash=_hash_token(raw_refresh),
        client_id=old_token.client_id,
        user_id=old_token.user_id,
        scopes=old_token.scopes,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        refresh_expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )
    db.add(new_token)
    await db.commit()
    return raw_access, raw_refresh


async def revoke_token(db: AsyncSession, raw_token: str) -> None:
    token_hash = _hash_token(raw_token)
    result = await db.execute(
        select(OAuthAccessToken).where(
            (OAuthAccessToken.access_token_hash == token_hash) |
            (OAuthAccessToken.refresh_token_hash == token_hash)
        )
    )
    token = result.scalar_one_or_none()
    if token and token.revoked_at is None:
        token.revoked_at = datetime.now(timezone.utc)
        await db.commit()


async def validate_access_token(db: AsyncSession, raw_token: str) -> OAuthAccessToken:
    token_hash = _hash_token(raw_token)
    result = await db.execute(select(OAuthAccessToken).where(OAuthAccessToken.access_token_hash == token_hash))
    token = result.scalar_one_or_none()

    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token")
    if token.revoked_at is not None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token revoked")
    if token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")

    return token
