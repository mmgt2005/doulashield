from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import CurrentUser, get_current_user, get_db
from app.schemas.oauth import AuthorizeConfirmRequest, RevokeRequest, TokenRequest, TokenResponse
from app.services.oauth_service import (
    create_authorization_code,
    exchange_code,
    get_client_by_client_id,
    refresh_access_token,
    revoke_token,
)

router = APIRouter(prefix="/oauth", tags=["oauth"])


@router.get("/authorize")
async def authorize(
    response_type: str = Query(...),
    client_id: str = Query(...),
    redirect_uri: str = Query(...),
    scope: str = Query(...),
    state: str = Query(...),
    code_challenge: str = Query(...),
    code_challenge_method: str = Query(default="S256"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if response_type != "code":
        raise HTTPException(status_code=400, detail="Only response_type=code is supported")
    if code_challenge_method != "S256":
        raise HTTPException(status_code=400, detail="Only S256 code_challenge_method is supported")

    client = await get_client_by_client_id(db, client_id)
    if not client:
        raise HTTPException(status_code=400, detail="Unknown client_id")

    allowed = client.redirect_uris or []
    if redirect_uri not in allowed:
        raise HTTPException(status_code=400, detail="redirect_uri not registered for this client")

    requested_scopes = scope.split()
    allowed_scopes = set(client.allowed_scopes or [])
    for s in requested_scopes:
        if s not in allowed_scopes:
            raise HTTPException(status_code=400, detail=f"Scope not allowed: {s}")

    return {
        "client_name": client.name,
        "scopes": requested_scopes,
        "state": state,
        "redirect_uri": redirect_uri,
        "code_challenge": code_challenge,
        "code_challenge_method": code_challenge_method,
    }


@router.post("/authorize/confirm")
async def authorize_confirm(
    body: AuthorizeConfirmRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> dict:
    client = await get_client_by_client_id(db, body.client_id)
    if not client:
        raise HTTPException(status_code=400, detail="Unknown client_id")

    code = await create_authorization_code(
        db=db,
        client_id=client.id,
        user_id=current_user.id,
        scopes=body.scopes,
        code_challenge=body.code_challenge,
        code_challenge_method=body.code_challenge_method,
        redirect_uri=body.redirect_uri,
    )

    return {"code": code, "state": body.state}


@router.post("/token", response_model=TokenResponse)
async def token(
    body: TokenRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    if body.grant_type == "authorization_code":
        if not body.code or not body.code_verifier or not body.redirect_uri:
            raise HTTPException(status_code=400, detail="Missing required fields for authorization_code grant")
        raw_access, raw_refresh = await exchange_code(
            db=db,
            code=body.code,
            code_verifier=body.code_verifier,
            redirect_uri=body.redirect_uri,
        )
        return TokenResponse(
            access_token=raw_access,
            token_type="Bearer",
            expires_in=3600,
            refresh_token=raw_refresh,
            scope="",
        )
    elif body.grant_type == "refresh_token":
        if not body.refresh_token:
            raise HTTPException(status_code=400, detail="Missing refresh_token")
        raw_access, raw_refresh = await refresh_access_token(db=db, raw_refresh_token=body.refresh_token)
        return TokenResponse(
            access_token=raw_access,
            token_type="Bearer",
            expires_in=3600,
            refresh_token=raw_refresh,
            scope="",
        )
    else:
        raise HTTPException(status_code=400, detail="Unsupported grant_type")


@router.post("/revoke", status_code=status.HTTP_200_OK)
async def revoke(
    body: RevokeRequest,
    db: AsyncSession = Depends(get_db),
) -> dict:
    await revoke_token(db=db, raw_token=body.token)
    return {"revoked": True}
