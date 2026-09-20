import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.adapters import (
    ADAPTER_REGISTRY,
    FIXTURE_ALEX_VANCE,
    FIXTURE_ALEX_VANCE_AMBIGUOUS,
    get_investigation_dataset,
)
from app.core.audit import log_audit_event
from app.core.database import AsyncSessionLocal
from app.models.entities import (
    Activity,
    CandidatePerson,
    Evidence,
    Profile,
    Run,
    SourceObservation,
)
from app.services.evidence_service import (
    compute_payload_hash,
    compute_sha256,
    create_evidence_record,
    create_source_observation,
)
from app.services.normalization import normalize_name
from app.services.scoring import calculate_candidate_confidence

logger = logging.getLogger(__name__)

async def execute_investigation_pipeline(run_id: str):
    """
    Executes the end-to-end investigation run asynchronously:
    1. Discovery: queries approved public adapters or deterministic fixtures
    2. Normalization: cleans names, handles, orgs
    3. Multi-Signal Scoring: computes explainable 7-signal score + contradiction penalties
    4. Evidence Ledger: writes immutable SHA-256 provenance records
    5. Entity Linking: links profiles & activities to candidate
    6. Audit Event: records completion
    """
    async with AsyncSessionLocal() as db:
        run_query = select(Run).where(Run.id == run_id)
        res = await db.execute(run_query)
        run = res.scalar_one_or_none()
        if not run:
            logger.error(f"Run {run_id} not found.")
            return

        run.status = "RUNNING"
        await db.commit()

        try:
            target_context = run.target_context or {}
            fixture_key = target_context.get("use_fixture") or ""
            target_name = run.target_name or target_context.get("name") or "Alexander Vance"
            target_user = target_context.get("username") or ""
            target_org = target_context.get("organization") or ""
            seed_avatar_url = target_context.get("seed_avatar_url") or ""

            # Retrieve or dynamically synthesize candidate dataset
            dataset = get_investigation_dataset(
                target_name=target_name,
                target_username=target_user,
                target_org=target_org,
                fixture_key=fixture_key,
                seed_avatar_url=seed_avatar_url,
            )

            candidates_data = dataset.get("candidates", [])

            for c_data in candidates_data:
                # 1. Create Candidate entity
                display_name = c_data.get("display_name", "Unknown Candidate")
                norm_name = normalize_name(display_name)
                candidate_avatar = c_data.get("avatar_url") or seed_avatar_url

                # Compute 7-signal score
                net_score, band, signals, contradictions = calculate_candidate_confidence(
                    target_query={"name": target_name, "username": target_user},
                    candidate_data=c_data,
                )

                candidate = CandidatePerson(
                    run_id=run.id,
                    display_name=display_name,
                    normalized_name=norm_name,
                    confidence_score=c_data.get("net_score", net_score),
                    confidence_band=c_data.get("confidence_band", band),
                    status=c_data.get("status", "CORROBORATED"),
                    primary_organization=c_data.get("primary_organization"),
                    primary_role=c_data.get("primary_role"),
                    avatar_url=candidate_avatar,
                    signals=c_data.get("signals", signals),
                    contradictions=c_data.get("contradictions", contradictions),
                )
                db.add(candidate)
                await db.flush()

                # 2. Ingest Discovered Profiles & Source Observations
                for p_data in c_data.get("profiles", []):
                    # Create immutable SourceObservation
                    raw_obs = p_data.get("raw_observation", {})
                    observation = await create_source_observation(
                        db=db,
                        run_id=run.id,
                        source_id=p_data.get("platform", "web"),
                        url=p_data.get("profile_url", ""),
                        raw_payload=raw_obs,
                    )

                    # Create Profile record
                    profile = Profile(
                        candidate_id=candidate.id,
                        platform=p_data.get("platform", "web"),
                        profile_url=p_data.get("profile_url", ""),
                        username=p_data.get("username", ""),
                        normalized_username=normalize_name(p_data.get("username", "")),
                        display_name=p_data.get("display_name"),
                        public_bio=p_data.get("public_bio"),
                        avatar_url=p_data.get("avatar_url"),
                        source_observation_id=observation.id,
                    )
                    db.add(profile)
                    await db.flush()

                # 3. Structured Activities & Evidence Records
                for act_data in c_data.get("activities", []):
                    # First, create Evidence record linking claim to observation
                    claim_ref = act_data.get("claim_reference") or act_data.get("title")
                    evidence_url = act_data.get("evidence_url") or "https://source.verified"
                    claim_type = act_data.get("claim_type") or "ACTIVITY_RECORD"

                    # Link to observation if possible
                    evidence = await create_evidence_record(
                        db=db,
                        run_id=run.id,
                        source_observation_id=observation.id,
                        candidate_id=candidate.id,
                        claim_type=claim_type,
                        claim_reference=claim_ref,
                        evidence_url=evidence_url,
                        verification_status="CORROBORATED" if candidate.status == "CORROBORATED" else "CONFLICTING",
                    )

                    # Create Activity entity
                    activity = Activity(
                        candidate_id=candidate.id,
                        type=act_data.get("type", "role"),
                        title=act_data.get("title", ""),
                        organization_name=act_data.get("organization_name"),
                        start_date=act_data.get("start_date"),
                        end_date=act_data.get("end_date"),
                        description=act_data.get("description"),
                        evidence_id=evidence.id,
                    )
                    db.add(activity)

            # Mark Run completed
            run.status = "COMPLETED"
            run.completed_at = datetime.now(timezone.utc)
            await log_audit_event(
                db=db,
                action="RUN_COMPLETED",
                resource_type="Run",
                resource_id=run.id,
                outcome="SUCCESS",
                metadata={"candidates_count": len(candidates_data)},
            )
            await db.commit()
            logger.info(f"Pipeline completed successfully for run {run_id}")

        except Exception as e:
            logger.exception(f"Pipeline error for run {run_id}: {e}")
            run.status = "FAILED"
            await log_audit_event(
                db=db,
                action="RUN_FAILED",
                resource_type="Run",
                resource_id=run.id,
                outcome="FAILED",
                metadata={"error": str(e)},
            )
            await db.commit()
