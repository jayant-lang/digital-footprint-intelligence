from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

# ------------------------------------------------------------------------------
# Run Schemas
# ------------------------------------------------------------------------------
class RunCreateRequest(BaseModel):
    target_name: Optional[str] = Field(None, description="Optional target display name or hint")
    target_username: Optional[str] = Field(None, description="Optional target username or handle")
    target_organization: Optional[str] = Field(None, description="Optional known organization")
    seed_avatar_url: Optional[str] = Field(None, description="Optional seed photo data URL or image URL")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional context parameters")
    authorization_confirmed: bool = Field(..., description="Mandatory affirmative consent checkbox")
    use_fixture: Optional[str] = Field(None, description="Pre-seeded fixture key for deterministic judging")

class RunResponse(BaseModel):
    id: str
    status: str
    authorization_confirmed: bool
    target_name: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    retention_expires_at: Optional[datetime] = None
    policy_version: str

class RunStatusResponse(BaseModel):
    id: str
    status: str
    progress_percentage: int
    current_stage: str
    candidates_count: int
    profiles_count: int
    evidence_count: int
    unresolved_conflicts: int

# ------------------------------------------------------------------------------
# Candidate Schemas
# ------------------------------------------------------------------------------
class SignalContribution(BaseModel):
    signal: str
    name: str
    score: float
    weight: float
    weighted_contribution: float
    details: Optional[str] = None

class ContradictionItem(BaseModel):
    penalty: float
    reason: str
    severity: str = "WARNING"

class EmailIntelligenceItem(BaseModel):
    email: str
    email_type: str  # VERIFIED_PUBLIC, CORPORATE_PATTERN, GRAVATAR_REGISTERED
    source: str
    mx_valid: Optional[bool] = None
    confidence: float = 1.0
    details: Optional[str] = None

class FootprintAccountItem(BaseModel):
    platform: str
    platform_name: str
    username: str
    profile_url: str
    status: str = "VERIFIED_ACTIVE"  # VERIFIED_ACTIVE, NOT_FOUND
    category: str = "Developer"
    details: Optional[str] = None
    avatar_url: Optional[str] = None

class OrgVerification(BaseModel):
    organization: Optional[str] = None
    requested_org: Optional[str] = None
    status: str = "UNVERIFIED"
    is_verified: bool = False
    evidence: List[str] = Field(default_factory=list)
    matched_role: Optional[str] = None
    matched_affiliation: Optional[str] = None
    details: Optional[str] = None
    confidence: float = 1.0
    company_page_url: Optional[str] = None
    corporate_interactions: List[Dict[str, Any]] = Field(default_factory=list)

class ProfileSummary(BaseModel):
    id: str
    platform: str
    profile_url: str
    username: str
    display_name: Optional[str] = None
    public_bio: Optional[str] = None
    avatar_url: Optional[str] = None
    observed_at: datetime

class CandidateResponse(BaseModel):
    id: str
    run_id: str
    display_name: str
    normalized_name: str
    confidence_score: float
    confidence_band: str # HIGH, MEDIUM, LOW, AMBIGUOUS_SPLIT, INSUFFICIENT
    status: str # CANDIDATE, CORROBORATED, CONFLICTING, REJECTED
    primary_organization: Optional[str] = None
    primary_role: Optional[str] = None
    avatar_url: Optional[str] = None
    signals: List[SignalContribution] = Field(default_factory=list)
    contradictions: List[ContradictionItem] = Field(default_factory=list)
    email_intelligence: List[EmailIntelligenceItem] = Field(default_factory=list)
    footprint_accounts: List[FootprintAccountItem] = Field(default_factory=list)
    org_verification: Optional[OrgVerification] = None
    profiles_count: int = 0
    profiles: List[ProfileSummary] = Field(default_factory=list)

class PresetProfileResponse(BaseModel):
    key: str
    name: str
    handle: str
    organization: str
    role: str
    location: str
    avatar_url: str
    bio: str

# ------------------------------------------------------------------------------
# Activity Schemas
# ------------------------------------------------------------------------------
class ActivityResponse(BaseModel):
    id: str
    candidate_id: str
    type: str # role, event, project, publication, product, patent
    title: str
    organization_name: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None
    evidence_id: Optional[str] = None

# ------------------------------------------------------------------------------
# Evidence & Observation Schemas
# ------------------------------------------------------------------------------
class EvidenceResponse(BaseModel):
    id: str
    run_id: str
    source_observation_id: str
    candidate_id: Optional[str] = None
    claim_type: str
    claim_reference: str
    evidence_url: str
    excerpt_hash: str
    observed_at: datetime
    verification_status: str

class SourceObservationResponse(BaseModel):
    id: str
    source_id: str
    url: str
    retrieved_at: datetime
    content_hash: str
    parser_version: str

# ------------------------------------------------------------------------------
# Relationship Graph Schemas
# ------------------------------------------------------------------------------
class GraphNode(BaseModel):
    id: str
    label: str
    type: str # Person, Profile, Organization, Project, Event, Publication
    properties: Dict[str, Any] = Field(default_factory=dict)

class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    relation: str # EMPLOYED_BY, MAINTAINS, SPOKE_AT, CONTRIBUTED_TO, OWNS_PROFILE
    confidence: float
    evidence_id: Optional[str] = None

class GraphResponse(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]

# ------------------------------------------------------------------------------
# Audit & Admin Schemas
# ------------------------------------------------------------------------------
class AuditEventResponse(BaseModel):
    id: str
    actor_id: str
    action: str
    resource_type: str
    resource_id: str
    timestamp: datetime
    request_id: Optional[str] = None
    outcome: str
    metadata_redacted: Optional[Dict[str, Any]] = None
