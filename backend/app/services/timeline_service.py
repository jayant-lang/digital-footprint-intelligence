from typing import Any, Dict, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import Activity, CandidatePerson

async def generate_run_timeline(db: AsyncSession, run_id: str) -> List[Dict[str, Any]]:
    """
    Generates a chronologically sorted activity stream from verified activities.
    Every event links back to its supporting evidence record.
    """
    query = (
        select(Activity, CandidatePerson.display_name)
        .join(CandidatePerson, Activity.candidate_id == CandidatePerson.id)
        .where(CandidatePerson.run_id == run_id)
    )
    res = await db.execute(query)
    rows = res.all()

    timeline_items = []
    for activity, candidate_name in rows:
        timeline_items.append({
            "id": activity.id,
            "candidate_id": activity.candidate_id,
            "candidate_name": candidate_name,
            "type": activity.type,
            "title": activity.title,
            "organization": activity.organization_name,
            "start_date": activity.start_date or "Approximate",
            "end_date": activity.end_date,
            "description": activity.description,
            "evidence_id": activity.evidence_id,
        })

    # Sort chronologically by start_date descending (latest first)
    timeline_items.sort(key=lambda x: str(x.get("start_date") or ""), reverse=True)
    return timeline_items
