import logging
from typing import Any, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import AuditEvent

logger = logging.getLogger("audit")

async def log_audit_event(
    db: AsyncSession,
    action: str,
    resource_type: str,
    resource_id: str,
    actor_id: str = "evaluator@neurax.local",
    outcome: str = "SUCCESS",
    metadata: Optional[Dict[str, Any]] = None,
    request_id: Optional[str] = None,
) -> AuditEvent:
    # Filter out potential sensitive keys from metadata
    safe_metadata = {}
    if metadata:
        for k, v in metadata.items():
            if any(secret_term in k.lower() for secret_term in ["token", "password", "secret", "image_bytes", "key"]):
                safe_metadata[k] = "[REDACTED]"
            else:
                safe_metadata[k] = v

    event = AuditEvent(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        outcome=outcome,
        metadata_redacted=safe_metadata,
        request_id=request_id,
    )
    db.add(event)
    await db.flush()
    logger.info(f"AUDIT: action={action} resource={resource_type}:{resource_id} actor={actor_id} outcome={outcome}")
    return event
