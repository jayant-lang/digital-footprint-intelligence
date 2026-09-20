from typing import Any, Dict, List, Tuple
from app.services.normalization import (
    jaro_winkler_similarity,
    normalize_name,
    normalize_organization,
    normalize_username,
)

def evaluate_identity_collision(
    cand_a: Dict[str, Any],
    cand_b: Dict[str, Any],
) -> Tuple[bool, str, List[Dict[str, Any]]]:
    """
    Evaluates whether two candidate observations represent the same individual
    or a homonym collision (two distinct individuals sharing the same name).

    Returns:
      - is_same_person: bool
      - resolution_status: 'MERGE', 'AMBIGUOUS_SPLIT', 'INSUFFICIENT_EVIDENCE'
      - conflict_reasons: List of detected contradictions
    """
    name_a = normalize_name(cand_a.get("display_name", ""))
    name_b = normalize_name(cand_b.get("display_name", ""))

    name_sim = jaro_winkler_similarity(name_a, name_b)
    if name_sim < 0.70:
        return False, "DISTINCT_NAMES", []

    # Check organizational and geographic overlap
    org_a = normalize_organization(cand_a.get("primary_organization", ""))
    org_b = normalize_organization(cand_b.get("primary_organization", ""))

    loc_a = cand_a.get("location", "").lower().strip()
    loc_b = cand_b.get("location", "").lower().strip()

    conflicts = []

    # Organizational conflict check
    if org_a and org_b and org_a != org_b:
        # Check if one is a sub-organization or subsidiary
        if org_a not in org_b and org_b not in org_a:
            conflicts.append({
                "type": "ORGANIZATIONAL_CONFLICT",
                "severity": "CRITICAL",
                "description": f"Conflicting primary organizations: '{cand_a.get('primary_organization')}' vs '{cand_b.get('primary_organization')}'",
                "penalty": 0.25,
            })

    # Geographic conflict check (if present)
    if loc_a and loc_b and loc_a != loc_b:
        conflicts.append({
            "type": "GEOGRAPHIC_CONFLICT",
            "severity": "HIGH",
            "description": f"Disparate geographic locations: '{cand_a.get('location')}' vs '{cand_b.get('location')}'",
            "penalty": 0.20,
        })

    # If critical conflicts are detected, prohibit merging
    if conflicts:
        return False, "AMBIGUOUS_SPLIT", conflicts

    # If there is strong organizational or profile corroboration, allow merge
    if org_a and org_b and org_a == org_b:
        return True, "MERGE", []

    return False, "INSUFFICIENT_EVIDENCE", [
        {
            "type": "WEAK_SIGNAL_ONLY",
            "severity": "WARNING",
            "description": "Shared display name without corroborating organization or domain cross-references.",
            "penalty": 0.15,
        }
    ]
