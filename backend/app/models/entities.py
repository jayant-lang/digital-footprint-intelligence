import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.core.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

class Run(Base):
    __tablename__ = "runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    owner_id = Column(String(36), nullable=True)
    status = Column(String(32), default="QUEUED", index=True) # QUEUED, RUNNING, COMPLETED, PARTIAL, FAILED, DELETED
    authorization_confirmed = Column(Boolean, default=False, nullable=False)
    target_name = Column(String(255), nullable=True)
    target_context = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    retention_expires_at = Column(DateTime, nullable=True)
    policy_version = Column(String(32), default="v1.0-neurax")

    # Relationships
    input_artifacts = relationship("InputArtifact", back_populates="run", cascade="all, delete-orphan")
    candidates = relationship("CandidatePerson", back_populates="run", cascade="all, delete-orphan")
    source_observations = relationship("SourceObservation", back_populates="run", cascade="all, delete-orphan")
    evidence_records = relationship("Evidence", back_populates="run", cascade="all, delete-orphan")
    relationships = relationship("Relationship", back_populates="run", cascade="all, delete-orphan")

class InputArtifact(Base):
    __tablename__ = "input_artifacts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    run_id = Column(String(36), ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, index=True)
    object_key = Column(String(512), nullable=False)
    sha256 = Column(String(64), nullable=False)
    mime_type = Column(String(64), nullable=False)
    byte_size = Column(Integer, nullable=False)
    pixel_dimensions = Column(String(32), nullable=True)
    retention_expires_at = Column(DateTime, nullable=True)

    run = relationship("Run", back_populates="input_artifacts")

class CandidatePerson(Base):
    __tablename__ = "candidate_persons"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    run_id = Column(String(36), ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, index=True)
    display_name = Column(String(255), nullable=False, index=True)
    normalized_name = Column(String(255), nullable=False, index=True)
    confidence_score = Column(Float, default=0.0, nullable=False)
    confidence_band = Column(String(32), default="INSUFFICIENT") # HIGH, MEDIUM, LOW, AMBIGUOUS_SPLIT, INSUFFICIENT
    status = Column(String(32), default="CANDIDATE") # CANDIDATE, CORROBORATED, CONFLICTING, REJECTED
    primary_organization = Column(String(255), nullable=True)
    primary_role = Column(String(255), nullable=True)
    avatar_url = Column(String(1024), nullable=True)
    signals = Column(JSON, nullable=True) # Granular weighted score contributions
    contradictions = Column(JSON, nullable=True) # Contradiction penalties and conflict reasons
    email_intelligence = Column(JSON, nullable=True) # Discovered and verified public/corporate emails
    footprint_accounts = Column(JSON, nullable=True) # Discovered social and developer platform accounts
    org_verification = Column(JSON, nullable=True) # Organization affiliation verification status & details
    created_at = Column(DateTime, default=utc_now, nullable=False)

    run = relationship("Run", back_populates="candidates")
    profiles = relationship("Profile", back_populates="candidate", cascade="all, delete-orphan")
    activities = relationship("Activity", back_populates="candidate", cascade="all, delete-orphan")

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    candidate_id = Column(String(36), ForeignKey("candidate_persons.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(64), nullable=False, index=True) # github, linkedin, youtube, etc.
    profile_url = Column(String(1024), nullable=False)
    username = Column(String(255), nullable=False)
    normalized_username = Column(String(255), nullable=False)
    display_name = Column(String(255), nullable=True)
    public_bio = Column(Text, nullable=True)
    avatar_url = Column(String(1024), nullable=True)
    observed_at = Column(DateTime, default=utc_now, nullable=False)
    source_observation_id = Column(String(36), ForeignKey("source_observations.id", ondelete="SET NULL"), nullable=True)

    candidate = relationship("CandidatePerson", back_populates="profiles")
    source_observation = relationship("SourceObservation")

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    normalized_name = Column(String(255), nullable=False, unique=True, index=True)
    display_name = Column(String(255), nullable=False)
    canonical_domain = Column(String(255), nullable=True, index=True)

class Activity(Base):
    __tablename__ = "activities"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    candidate_id = Column(String(36), ForeignKey("candidate_persons.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(64), nullable=False, index=True) # role, event, project, publication, product, patent
    title = Column(String(512), nullable=False)
    organization_name = Column(String(255), nullable=True)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)
    start_date = Column(String(32), nullable=True)
    end_date = Column(String(32), nullable=True)
    description = Column(Text, nullable=True)
    evidence_id = Column(String(36), ForeignKey("evidence.id", ondelete="SET NULL"), nullable=True)

    candidate = relationship("CandidatePerson", back_populates="activities")
    evidence = relationship("Evidence")

class SourceObservation(Base):
    __tablename__ = "source_observations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    run_id = Column(String(36), ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, index=True)
    source_id = Column(String(64), nullable=False) # github, linkedin, etc.
    url = Column(String(1024), nullable=False)
    retrieved_at = Column(DateTime, default=utc_now, nullable=False)
    content_hash = Column(String(64), nullable=False) # SHA-256
    parser_version = Column(String(32), default="1.0.0")
    raw_data = Column(JSON, nullable=True)

    run = relationship("Run", back_populates="source_observations")
    evidence_records = relationship("Evidence", back_populates="source_observation")

class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    run_id = Column(String(36), ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, index=True)
    source_observation_id = Column(String(36), ForeignKey("source_observations.id", ondelete="CASCADE"), nullable=False, index=True)
    candidate_id = Column(String(36), ForeignKey("candidate_persons.id", ondelete="SET NULL"), nullable=True, index=True)
    claim_type = Column(String(64), nullable=False) # EMPLOYMENT_ROLE, PROJECT_LEADERSHIP, KEYNOTE_SPEAKER, etc.
    claim_reference = Column(Text, nullable=False)
    evidence_url = Column(String(1024), nullable=False)
    excerpt_hash = Column(String(64), nullable=False) # SHA-256
    observed_at = Column(DateTime, default=utc_now, nullable=False)
    verification_status = Column(String(32), default="OBSERVED") # OBSERVED, CORROBORATED, CONFLICTING, UNVERIFIED

    run = relationship("Run", back_populates="evidence_records")
    source_observation = relationship("SourceObservation", back_populates="evidence_records")

class Relationship(Base):
    __tablename__ = "relationships"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    run_id = Column(String(36), ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, index=True)
    from_entity_type = Column(String(64), nullable=False) # Person, Profile, Org, Project, Event
    from_entity_id = Column(String(36), nullable=False)
    from_entity_label = Column(String(255), nullable=False)
    relation_type = Column(String(64), nullable=False) # EMPLOYED_BY, MAINTAINS, SPOKE_AT, CONTRIBUTED_TO, OWNS_PROFILE
    to_entity_type = Column(String(64), nullable=False)
    to_entity_id = Column(String(36), nullable=False)
    to_entity_label = Column(String(255), nullable=False)
    confidence = Column(Float, default=1.0)
    evidence_id = Column(String(36), ForeignKey("evidence.id", ondelete="SET NULL"), nullable=True)

    run = relationship("Run", back_populates="relationships")
    evidence = relationship("Evidence")

class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    actor_id = Column(String(36), default="evaluator@neurax.local")
    action = Column(String(64), nullable=False, index=True) # RUN_CREATED, RUN_STARTED, CONSENT_VERIFIED, SOURCE_QUERIED, RUN_DELETED
    resource_type = Column(String(64), nullable=False)
    resource_id = Column(String(36), nullable=False)
    timestamp = Column(DateTime, default=utc_now, nullable=False, index=True)
    request_id = Column(String(64), nullable=True)
    outcome = Column(String(32), default="SUCCESS") # SUCCESS, DENIED, FAILED
    metadata_redacted = Column(JSON, nullable=True)
