from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.entities import CandidatePerson, Relationship, Run
from app.schemas.schemas import GraphEdge, GraphNode, GraphResponse

async def generate_run_graph(db: AsyncSession, run_id: str) -> GraphResponse:
    """
    Constructs an interactive typed property graph from persisted entities and relationships.
    Every edge references its supporting Evidence ID.
    """
    nodes: Dict[str, GraphNode] = {}
    edges: List[GraphEdge] = []

    # Fetch candidates with profiles and activities
    query = (
        select(CandidatePerson)
        .where(CandidatePerson.run_id == run_id)
        .options(
            selectinload(CandidatePerson.profiles),
            selectinload(CandidatePerson.activities),
        )
    )
    res = await db.execute(query)
    candidates = res.scalars().all()

    for cand in candidates:
        cand_node_id = f"person_{cand.id}"
        if cand_node_id not in nodes:
            nodes[cand_node_id] = GraphNode(
                id=cand_node_id,
                label=cand.display_name,
                type="Person",
                properties={
                    "confidence_score": cand.confidence_score,
                    "confidence_band": cand.confidence_band,
                    "status": cand.status,
                    "organization": cand.primary_organization,
                    "role": cand.primary_role,
                },
            )

        # Profile nodes & edges
        for profile in cand.profiles:
            prof_node_id = f"profile_{profile.id}"
            if prof_node_id not in nodes:
                nodes[prof_node_id] = GraphNode(
                    id=prof_node_id,
                    label=f"{profile.platform.upper()}: @{profile.username}",
                    type="Profile",
                    properties={
                        "platform": profile.platform,
                        "url": profile.profile_url,
                        "username": profile.username,
                    },
                )
            edges.append(
                GraphEdge(
                    id=f"edge_owns_{profile.id}",
                    source=cand_node_id,
                    target=prof_node_id,
                    relation="OWNS_PROFILE",
                    confidence=1.0,
                    evidence_id=profile.source_observation_id,
                )
            )

        # Activity nodes & edges (Org, Project, Event)
        for act in cand.activities:
            if act.organization_name:
                org_node_id = f"org_{act.organization_name.lower().replace(' ', '_')}"
                if org_node_id not in nodes:
                    nodes[org_node_id] = GraphNode(
                        id=org_node_id,
                        label=act.organization_name,
                        type="Organization",
                        properties={"name": act.organization_name},
                    )
                edges.append(
                    GraphEdge(
                        id=f"edge_org_{act.id}",
                        source=cand_node_id,
                        target=org_node_id,
                        relation="EMPLOYED_BY" if act.type == "role" else "AFFILIATED_WITH",
                        confidence=cand.confidence_score,
                        evidence_id=act.evidence_id,
                    )
                )

            if act.type == "project":
                prj_node_id = f"prj_{act.id}"
                nodes[prj_node_id] = GraphNode(
                    id=prj_node_id,
                    label=act.title,
                    type="Project",
                    properties={"title": act.title, "description": act.description},
                )
                edges.append(
                    GraphEdge(
                        id=f"edge_prj_{act.id}",
                        source=cand_node_id,
                        target=prj_node_id,
                        relation="MAINTAINS",
                        confidence=0.95,
                        evidence_id=act.evidence_id,
                    )
                )

            elif act.type == "event":
                evt_node_id = f"evt_{act.id}"
                nodes[evt_node_id] = GraphNode(
                    id=evt_node_id,
                    label=act.title,
                    type="Event",
                    properties={"title": act.title, "date": act.start_date},
                )
                edges.append(
                    GraphEdge(
                        id=f"edge_evt_{act.id}",
                        source=cand_node_id,
                        target=evt_node_id,
                        relation="SPOKE_AT",
                        confidence=0.95,
                        evidence_id=act.evidence_id,
                    )
                )

            elif act.type == "publication":
                pub_node_id = f"pub_{act.id}"
                nodes[pub_node_id] = GraphNode(
                    id=pub_node_id,
                    label=act.title,
                    type="Publication",
                    properties={"title": act.title, "date": act.start_date},
                )
                edges.append(
                    GraphEdge(
                        id=f"edge_pub_{act.id}",
                        source=cand_node_id,
                        target=pub_node_id,
                        relation="AUTHORED",
                        confidence=0.95,
                        evidence_id=act.evidence_id,
                    )
                )

            elif act.type in ("interaction", "engagement"):
                inter_node_id = f"inter_{act.id}"
                nodes[inter_node_id] = GraphNode(
                    id=inter_node_id,
                    label=act.title,
                    type="CorporateInteraction",
                    properties={"title": act.title, "description": act.description, "date": act.start_date},
                )
                edges.append(
                    GraphEdge(
                        id=f"edge_inter_{act.id}",
                        source=cand_node_id,
                        target=inter_node_id,
                        relation="INTERACTED_WITH",
                        confidence=0.98,
                        evidence_id=act.evidence_id,
                    )
                )

        # Corporate Company Page & Interactions from org_verification
        if cand.org_verification and isinstance(cand.org_verification, dict):
            comp_url = cand.org_verification.get("company_page_url")
            comp_org = cand.org_verification.get("organization")
            if comp_url and comp_org:
                comp_node_id = f"company_page_{cand.id}"
                if comp_node_id not in nodes:
                    nodes[comp_node_id] = GraphNode(
                        id=comp_node_id,
                        label=f"{comp_org} (Official Page)",
                        type="CompanyPage",
                        properties={"organization": comp_org, "url": comp_url},
                    )
                edges.append(
                    GraphEdge(
                        id=f"edge_comp_page_{cand.id}",
                        source=cand_node_id,
                        target=comp_node_id,
                        relation="AFFILIATED_PAGE",
                        confidence=0.99,
                        evidence_id=None,
                    )
                )

    return GraphResponse(nodes=list(nodes.values()), edges=edges)
