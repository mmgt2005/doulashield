from __future__ import annotations

import hashlib
import hmac
import json
import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.encryption import decrypt_field
from app.models.oauth_client import OAuthClient
from app.models.webhook_delivery import WebhookDelivery

_RETRY_DELAYS_MINUTES = [1, 5, 15, 60, 360]
_PERMANENT_FAIL_HOURS = 48


def _sign_payload(secret: str, payload_bytes: bytes, timestamp_ms: int) -> str:
    msg = f"{timestamp_ms}.".encode() + payload_bytes
    sig = hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()
    return f"t={timestamp_ms},v1={sig}"


async def dispatch_event(
    db: AsyncSession,
    client_id: uuid.UUID,
    event_type: str,
    payload: dict[str, Any],
) -> WebhookDelivery:
    event_id = str(uuid.uuid4())
    delivery = WebhookDelivery(
        oauth_client_id=client_id,
        event_id=event_id,
        event_type=event_type,
        payload=payload,
        attempt_count=0,
        next_attempt_at=datetime.now(timezone.utc),
    )
    db.add(delivery)
    await db.commit()
    await db.refresh(delivery)
    return delivery


async def _send_now(
    db: AsyncSession,
    delivery: WebhookDelivery,
    client: OAuthClient,
) -> int:
    """Attempt to send a single delivery. Returns HTTP status code or 0 on network error."""
    if not client.webhook_url:
        return 0

    secret = None
    if client.webhook_secret_encrypted:
        try:
            secret = decrypt_field(client.webhook_secret_encrypted)
        except Exception:
            pass

    payload_bytes = json.dumps(delivery.payload, default=str).encode()
    timestamp_ms = int(time.time() * 1000)

    headers = {
        "Content-Type": "application/json",
        "X-DoulaShield-Event": delivery.event_type,
        "X-DoulaShield-Delivery": delivery.event_id,
    }
    if secret:
        headers["X-DoulaShield-Signature"] = _sign_payload(secret, payload_bytes, timestamp_ms)

    try:
        async with httpx.AsyncClient(timeout=10) as http:
            resp = await http.post(
                client.webhook_url,
                content=payload_bytes,
                headers=headers,
            )
            return resp.status_code
    except Exception:
        return 0


async def run_webhook_retry_job(db: AsyncSession) -> None:
    """Process pending webhook deliveries. Called every 5 minutes by APScheduler."""
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(WebhookDelivery).where(
            WebhookDelivery.delivered_at.is_(None),
            WebhookDelivery.failed_permanently_at.is_(None),
            WebhookDelivery.next_attempt_at <= now,
        ).limit(100)
    )
    deliveries = result.scalars().all()

    for delivery in deliveries:
        client_result = await db.execute(
            select(OAuthClient).where(OAuthClient.id == delivery.oauth_client_id)
        )
        client = client_result.scalar_one_or_none()
        if not client or not client.webhook_url:
            delivery.failed_permanently_at = now
            continue

        status_code = await _send_now(db, delivery, client)
        delivery.attempt_count = (delivery.attempt_count or 0) + 1
        delivery.last_response_status = status_code if status_code else None

        if 200 <= status_code < 300:
            delivery.delivered_at = now
        else:
            attempt = delivery.attempt_count
            age_hours = (now - delivery.created_at).total_seconds() / 3600
            if age_hours >= _PERMANENT_FAIL_HOURS or attempt > len(_RETRY_DELAYS_MINUTES):
                delivery.failed_permanently_at = now
            else:
                delay_minutes = _RETRY_DELAYS_MINUTES[min(attempt - 1, len(_RETRY_DELAYS_MINUTES) - 1)]
                delivery.next_attempt_at = now + timedelta(minutes=delay_minutes)

    await db.commit()
