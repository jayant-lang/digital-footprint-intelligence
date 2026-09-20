import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import Evidence, SourceObservation

def compute_sha256(content: str) -> str:
    """Computes a hexadecimal SHA-256 hash for raw content or structured payloads."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def compute_payload_hash(data: Dict[str, Any]) -> str:
    """Computes a deterministic hash of a JSON-serializable dictionary."""
    serialized = json.dumps(data, sort_keys=True)
    return compute_sha256(serialized)

async def create_source_observation(
    db: AsyncSession,
    run_id: str,
    source_id: str,
    url: str,
    raw_payload: Dict[str, Any],
    parser_version: str = "1.0.0",
) -> SourceObservation:
    """
    Creates an immutable SourceObservation representing the exact raw snapshot retrieved from an approved source.
    """
    content_hash = compute_payload_hash(raw_payload)
    observation = SourceObservation(
        run_id=run_id,
        source_id=source_id,
        url=url,
        content_hash=content_hash,
        parser_version=parser_version,
        raw_data=raw_payload,
    )
    db.add(observation)
    await db.flush()
    return observation

async def create_evidence_record(
    db: AsyncSession,
    run_id: str,
    source_observation_id: str,
    claim_type: str,
    claim_reference: str,
    evidence_url: str,
    candidate_id: Optional[str] = None,
    verification_status: str = "OBSERVED",
) -> Evidence:
    """
    Creates an immutable Evidence record linking a material claim to its verifiable source observation.
    """
    excerpt_hash = compute_sha256(claim_reference)
    evidence = Evidence(
        run_id=run_id,
        source_observation_id=source_observation_id,
        candidate_id=candidate_id,
        claim_type=claim_type,
        claim_reference=claim_reference,
        evidence_url=evidence_url,
        excerpt_hash=excerpt_hash,
        verification_status=verification_status,
    )
    db.add(evidence)
    await db.flush()
    return evidence

async def update_evidence_status(
    db: AsyncSession,
    evidence_id: str,
    new_status: str, # OBSERVED, CORROBORATED, CONFLICTING
) -> Optional[Evidence]:
    query = select(Evidence).where(Evidence.id == evidence_id)
    res = await db.execute(query)
    evidence = res.scalar_one_or_none()
    if evidence:
        evidence.verification_status = new_status
        await db.flush()
    return evidence
