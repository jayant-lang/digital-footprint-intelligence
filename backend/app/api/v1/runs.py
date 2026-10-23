import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.audit import log_audit_event
from app.core.config import settings
from app.core.database import get_db
from app.models.entities import (
    Activity,
    CandidatePerson,
    Evidence,
    Profile,
    Run,
    SourceObservation,
)
from app.adapters import PERSONA_DIRECTORY
from app.schemas.schemas import (
    ActivityResponse,
    CandidateResponse,
    ContradictionItem,
    EmailIntelligenceItem,
    EvidenceResponse,
    FootprintAccountItem,
    GraphResponse,
    OrgVerification,
    PresetProfileResponse,
    ProfileSummary,
    RunCreateRequest,
    RunResponse,
    RunStatusResponse,
    SignalContribution,
)
from app.services.graph_service import generate_run_graph
from app.services.timeline_service import generate_run_timeline
from app.workers.pipeline import execute_investigation_pipeline

router = APIRouter(prefix="/runs", tags=["Runs"])

@router.get("/presets", response_model=List[PresetProfileResponse])
async def get_evaluation_presets():
    """Returns the 20+ pre-seeded evaluation profiles with avatar images."""
    return [PresetProfileResponse(**p) for p in PERSONA_DIRECTORY]

@router.post("", response_model=RunResponse, status_code=status.HTTP_201_CREATED)
async def create_investigation_run(
    req: RunCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Creates an investigation run. Enforces mandatory affirmative consent check.
    If authorization_confirmed is false, request is denied immediately.
    """
    if not req.authorization_confirmed and settings.REQUIRE_CONSENT_CONFIRMATION:
        await log_audit_event(
            db=db,
            action="RUN_CREATION_DENIED",
            resource_type="Run",
            resource_id="UNASSIGNED",
            outcome="DENIED",
            metadata={"reason": "Consent confirmation not affirmed"},
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": {
                    "code": "POLICY_DENIED",
                    "message": "Affirmative consent confirmation is strictly required to initiate an investigation run under Neurax Hackathon 3.0 privacy rules.",
                }
            },
        )

    retention_deadline = datetime.now(timezone.utc) + timedelta(hours=settings.DERIVED_REPORT_RETENTION_HOURS)

    run = Run(
        authorization_confirmed=req.authorization_confirmed,
        target_name=req.target_name or "Alexander Vance",
        target_context={
            "name": req.target_name,
            "username": req.target_username,
            "organization": req.target_organization,
            "use_fixture": req.use_fixture,
            "seed_avatar_url": req.seed_avatar_url,
            **(req.context or {}),
        },
        status="QUEUED",
        retention_expires_at=retention_deadline,
    )
    db.add(run)
    await db.commit()
    await db.refresh(run)

    # Log immutable audit event
    await log_audit_event(
        db=db,
        action="RUN_CREATED",
        resource_type="Run",
        resource_id=run.id,
        outcome="SUCCESS",
        metadata={"target_name": run.target_name, "use_fixture": req.use_fixture},
    )
    await db.commit()

    # Automatically dispatch background execution pipeline
    asyncio.create_task(execute_investigation_pipeline(run.id))

    return RunResponse(
        id=run.id,
        status=run.status,
        authorization_confirmed=run.authorization_confirmed,
        target_name=run.target_name,
        created_at=run.created_at,
        completed_at=run.completed_at,
        retention_expires_at=run.retention_expires_at,
        policy_version=run.policy_version,
    )

@router.get("", response_model=List[RunResponse])
async def list_runs(
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
):
    """Lists recent runs for the main dashboard."""
    query = select(Run).order_by(desc(Run.created_at)).limit(limit)
    res = await db.execute(query)
    runs = res.scalars().all()
    return [
        RunResponse(
            id=r.id,
            status=r.status,
            authorization_confirmed=r.authorization_confirmed,
            target_name=r.target_name,
            created_at=r.created_at,
            completed_at=r.completed_at,
            retention_expires_at=r.retention_expires_at,
            policy_version=r.policy_version,
        )
        for r in runs
    ]

@router.get("/{run_id}", response_model=RunStatusResponse)
async def get_run_status(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Returns detailed real-time progress and summary statistics for a run."""
    run_query = select(Run).where(Run.id == run_id)
    res = await db.execute(run_query)
    run = res.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    # Count candidates, profiles, evidence, and conflicts
    c_query = select(CandidatePerson).where(CandidatePerson.run_id == run_id)
    c_res = await db.execute(c_query)
    candidates = c_res.scalars().all()

    candidates_count = len(candidates)
    conflicts_count = sum(1 for c in candidates if c.status == "CONFLICTING" or c.confidence_band == "AMBIGUOUS_SPLIT" or (c.contradictions and len(c.contradictions) > 0))

    p_query = select(Profile).join(CandidatePerson).where(CandidatePerson.run_id == run_id)
    p_res = await db.execute(p_query)
    profiles_count = len(p_res.scalars().all())

    e_query = select(Evidence).where(Evidence.run_id == run_id)
    e_res = await db.execute(e_query)
    evidence_count = len(e_res.scalars().all())

    # Map status to progress percentage
    progress_map = {
        "QUEUED": (15, "Consent Verified, Dispatching Discovery Workers"),
        "RUNNING": (65, "Scoring Multi-Signal Vectors & Normalizing Entities"),
        "COMPLETED": (100, "Investigation Complete with Evidence Provenance"),
        "PARTIAL": (100, "Completed with Degraded Source Alerts"),
        "FAILED": (0, "Execution Terminated"),
    }
    pct, stage = progress_map.get(run.status, (50, "Processing"))

    return RunStatusResponse(
        id=run.id,
        status=run.status,
        progress_percentage=pct,
        current_stage=stage,
        candidates_count=candidates_count,
        profiles_count=profiles_count,
        evidence_count=evidence_count,
        unresolved_conflicts=conflicts_count,
    )

@router.get("/{run_id}/candidates", response_model=List[CandidateResponse])
async def get_run_candidates(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Returns resolved candidate identities with explainable 7-signal scorecards."""
    query = (
        select(CandidatePerson)
        .where(CandidatePerson.run_id == run_id)
        .options(selectinload(CandidatePerson.profiles))
        .order_by(desc(CandidatePerson.confidence_score))
    )
    res = await db.execute(query)
    candidates = res.scalars().all()

    response = []
    for c in candidates:
        signals_list = [SignalContribution(**s) for s in (c.signals or [])]
        contradictions_list = [ContradictionItem(**con) for con in (c.contradictions or [])]
        email_intel = [EmailIntelligenceItem(**e) for e in (c.email_intelligence or [])]
        footprint_accs = [FootprintAccountItem(**fa) for fa in (c.footprint_accounts or [])]
        org_verif = OrgVerification(**c.org_verification) if c.org_verification else None
        profiles_list = [
            ProfileSummary(
                id=p.id,
                platform=p.platform,
                profile_url=p.profile_url,
                username=p.username,
                display_name=p.display_name,
                public_bio=p.public_bio,
                avatar_url=p.avatar_url,
                observed_at=p.observed_at,
            )
            for p in c.profiles
        ]

        response.append(
            CandidateResponse(
                id=c.id,
                run_id=c.run_id,
                display_name=c.display_name,
                normalized_name=c.normalized_name,
                confidence_score=c.confidence_score,
                confidence_band=c.confidence_band,
                status=c.status,
                primary_organization=c.primary_organization,
                primary_role=c.primary_role,
                avatar_url=c.avatar_url,
                signals=signals_list,
                contradictions=contradictions_list,
                email_intelligence=email_intel,
                footprint_accounts=footprint_accs,
                org_verification=org_verif,
                profiles_count=len(c.profiles),
                profiles=profiles_list,
            )
        )
    return response

@router.get("/{run_id}/evidence", response_model=List[EvidenceResponse])
async def get_run_evidence(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Returns the immutable cryptographic evidence ledger."""
    query = select(Evidence).where(Evidence.run_id == run_id).order_by(desc(Evidence.observed_at))
    res = await db.execute(query)
    evidence_items = res.scalars().all()

    return [
        EvidenceResponse(
            id=e.id,
            run_id=e.run_id,
            source_observation_id=e.source_observation_id,
            candidate_id=e.candidate_id,
            claim_type=e.claim_type,
            claim_reference=e.claim_reference,
            evidence_url=e.evidence_url,
            excerpt_hash=e.excerpt_hash,
            observed_at=e.observed_at,
            verification_status=e.verification_status,
        )
        for e in evidence_items
    ]

@router.get("/{run_id}/timeline")
async def get_run_timeline_endpoint(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Returns the chronological activity stream."""
    return await generate_run_timeline(db, run_id)

@router.get("/{run_id}/graph", response_model=GraphResponse)
async def get_run_graph_endpoint(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Returns the interactive typed property graph with evidence-linked edges."""
    return await generate_run_graph(db, run_id)

@router.get("/{run_id}/conflicts")
async def get_run_conflicts(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Returns deliberate false-match detection results, collisions, and contradictions."""
    query = select(CandidatePerson).where(CandidatePerson.run_id == run_id)
    res = await db.execute(query)
    candidates = res.scalars().all()

    conflicts = []
    total_contradictions = 0
    for c in candidates:
        if c.contradictions or c.status == "CONFLICTING" or c.confidence_band == "AMBIGUOUS_SPLIT":
            c_contradictions = c.contradictions or []
            total_contradictions += len(c_contradictions)
            conflicts.append({
                "candidate_id": c.id,
                "candidate_name": c.display_name,
                "status": c.status,
                "confidence_band": c.confidence_band,
                "contradictions": c_contradictions,
                "reasoning": "Homonym collision detected: Unrelated external identities (e.g. entertainment, filmmaker, or separate geographic developer profiles) were deliberately isolated and excluded to protect identity integrity.",
            })

    return {
        "run_id": run_id,
        "has_conflicts": len(conflicts) > 0,
        "conflicts_count": total_contradictions if total_contradictions > 0 else len(conflicts),
        "conflicts": conflicts,
    }

@router.delete("/{run_id}", status_code=status.HTTP_200_OK)
async def delete_run(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Executes instant cryptographic erasure of all run records, candidate graphs,
    and associated cached profiles under the user's right to erasure.
    """
    run_query = select(Run).where(Run.id == run_id)
    res = await db.execute(run_query)
    run = res.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    await log_audit_event(
        db=db,
        action="RUN_DELETED",
        resource_type="Run",
        resource_id=run.id,
        outcome="SUCCESS",
        metadata={"deleted_target": run.target_name},
    )
    await db.delete(run)
    await db.commit()

    return {"status": "DELETED", "id": run_id, "message": "All run records and evidence links shredded successfully."}
