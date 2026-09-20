from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.entities import AuditEvent
from app.schemas.schemas import AuditEventResponse

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.get("", response_model=List[AuditEventResponse])
async def list_audit_events(
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
):
    """Retrieves immutable audit records for security and compliance review."""
    query = select(AuditEvent).order_by(desc(AuditEvent.timestamp)).limit(limit)
    res = await db.execute(query)
    events = res.scalars().all()
    return [
        AuditEventResponse(
            id=e.id,
            actor_id=e.actor_id,
            action=e.action,
            resource_type=e.resource_type,
            resource_id=e.resource_id,
            timestamp=e.timestamp,
            request_id=e.request_id,
            outcome=e.outcome,
            metadata_redacted=e.metadata_redacted,
        )
        for e in events
    ]
