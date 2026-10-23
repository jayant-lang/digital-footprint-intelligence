const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export interface RunSummary {
  id: string;
  status: string;
  authorization_confirmed: boolean;
  target_name?: string;
  created_at: string;
  completed_at?: string;
  policy_version: string;
}

export interface RunStatus {
  id: string;
  status: string;
  progress_percentage: number;
  current_stage: string;
  candidates_count: number;
  profiles_count: number;
  evidence_count: number;
  unresolved_conflicts: number;
}

export interface SignalContribution {
  signal: string;
  name: string;
  score: number;
  weight: number;
  weighted_contribution: number;
  details?: string;
}

export interface ContradictionItem {
  penalty: number;
  reason: string;
  severity: string;
}

export interface ProfileItem {
  id: string;
  platform: string;
  profile_url: string;
  username: string;
  display_name?: string;
  public_bio?: string;
  avatar_url?: string;
  observed_at: string;
}

export interface EmailIntelligenceItem {
  email: string;
  email_type: string;
  source: string;
  confidence: number;
  mx_valid?: boolean;
  details?: string;
}

export interface FootprintAccountItem {
  platform: string;
  platform_name: string;
  username: string;
  profile_url: string;
  avatar_url?: string;
  status: string;
  category?: string;
  details?: string;
}

export interface CorporateInteraction {
  type: string;
  platform: string;
  target_title: string;
  summary: string;
  url?: string;
  timestamp?: string;
  verified: boolean;
}

export interface OrgVerification {
  organization: string;
  status: string;
  confidence: number;
  is_verified: boolean;
  evidence: string[];
  matched_role?: string;
  company_page_url?: string;
  corporate_interactions?: CorporateInteraction[];
}

export interface Candidate {
  id: string;
  run_id: string;
  display_name: string;
  normalized_name: string;
  confidence_score: number;
  confidence_band: string;
  status: string;
  primary_organization?: string;
  primary_role?: string;
  avatar_url?: string;
  signals: SignalContribution[];
  contradictions: ContradictionItem[];
  profiles_count: number;
  profiles: ProfileItem[];
  email_intelligence?: EmailIntelligenceItem[];
  footprint_accounts?: FootprintAccountItem[];
  org_verification?: OrgVerification;
}

export interface PresetProfile {
  key: string;
  name: string;
  handle: string;
  organization: string;
  role: string;
  location: string;
  avatar_url: string;
  bio: string;
}

export interface EvidenceRecord {
  id: string;
  run_id: string;
  source_observation_id: string;
  candidate_id?: string;
  claim_type: string;
  claim_reference: string;
  evidence_url: string;
  excerpt_hash: string;
  observed_at: string;
  verification_status: string;
}

export interface TimelineItem {
  id: string;
  candidate_id: string;
  candidate_name: string;
  type: string;
  title: string;
  organization?: string;
  start_date: string;
  end_date?: string;
  description?: string;
  evidence_id?: string;
}

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  properties: Record<string, any>;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  relation: string;
  confidence: number;
  evidence_id?: string;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface AuditEvent {
  id: string;
  actor_id: string;
  action: string;
  resource_type: string;
  resource_id: string;
  timestamp: string;
  outcome: string;
  metadata_redacted?: Record<string, any>;
}

export async function fetchRuns(): Promise<RunSummary[]> {
  try {
    const res = await fetch(`${API_BASE}/runs`, { cache: "no-store" });
    if (!res.ok) return [];
    return await res.json();
  } catch (e) {
    console.error("fetchRuns error", e);
    return [];
  }
}

export async function fetchRunStatus(runId: string): Promise<RunStatus | null> {
  try {
    const res = await fetch(`${API_BASE}/runs/${runId}`, { cache: "no-store" });
    if (!res.ok) return null;
    return await res.json();
  } catch (e) {
    console.error("fetchRunStatus error", e);
    return null;
  }
}

export async function fetchCandidates(runId: string): Promise<Candidate[]> {
  try {
    const res = await fetch(`${API_BASE}/runs/${runId}/candidates`, { cache: "no-store" });
    if (!res.ok) return [];
    return await res.json();
  } catch (e) {
    console.error("fetchCandidates error", e);
    return [];
  }
}

export async function fetchEvidence(runId: string): Promise<EvidenceRecord[]> {
  try {
    const res = await fetch(`${API_BASE}/runs/${runId}/evidence`, { cache: "no-store" });
    if (!res.ok) return [];
    return await res.json();
  } catch (e) {
    console.error("fetchEvidence error", e);
    return [];
  }
}

export async function fetchTimeline(runId: string): Promise<TimelineItem[]> {
  try {
    const res = await fetch(`${API_BASE}/runs/${runId}/timeline`, { cache: "no-store" });
    if (!res.ok) return [];
    return await res.json();
  } catch (e) {
    console.error("fetchTimeline error", e);
    return [];
  }
}

export async function fetchGraph(runId: string): Promise<GraphData> {
  try {
    const res = await fetch(`${API_BASE}/runs/${runId}/graph`, { cache: "no-store" });
    if (!res.ok) return { nodes: [], edges: [] };
    return await res.json();
  } catch (e) {
    console.error("fetchGraph error", e);
    return { nodes: [], edges: [] };
  }
}

export async function fetchConflicts(runId: string): Promise<any> {
  try {
    const res = await fetch(`${API_BASE}/runs/${runId}/conflicts`, { cache: "no-store" });
    if (!res.ok) return { has_conflicts: false, conflicts: [] };
    return await res.json();
  } catch (e) {
    console.error("fetchConflicts error", e);
    return { has_conflicts: false, conflicts: [] };
  }
}

export async function fetchPresets(): Promise<PresetProfile[]> {
  try {
    const res = await fetch(`${API_BASE}/runs/presets`, { cache: "no-store" });
    if (!res.ok) return [];
    return await res.json();
  } catch (e) {
    console.error("fetchPresets error", e);
    return [];
  }
}

export async function createRun(payload: {
  target_name?: string;
  target_username?: string;
  target_organization?: string;
  seed_avatar_url?: string;
  authorization_confirmed: boolean;
  use_fixture?: string;
}): Promise<RunSummary> {
  const res = await fetch(`${API_BASE}/runs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail?.error?.message || "Failed to create run");
  }
  return await res.json();
}

export async function deleteRun(runId: string): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/runs/${runId}`, { method: "DELETE" });
    return res.ok;
  } catch (e) {
    return false;
  }
}

export async function fetchAuditLogs(): Promise<AuditEvent[]> {
  try {
    const res = await fetch(`${API_BASE}/audit`, { cache: "no-store" });
    if (!res.ok) return [];
    return await res.json();
  } catch (e) {
    return [];
  }
}
