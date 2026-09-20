from app.services.scoring import calculate_candidate_confidence

def test_high_confidence_scoring():
    target = {"name": "Alex Vance", "organization": "CyberShield Labs"}
    candidate = {
        "display_name": "Alexander Vance",
        "primary_organization": "CyberShield Labs",
        "image_similarity_score": 0.92,
        "domain_score": 0.90,
        "bio_score": 0.88,
        "temporal_score": 0.95,
        "profiles": [
            {"username": "alexvance"},
            {"username": "avance-sec"},
        ],
        "contradictions": [],
    }

    score, band, signals, contradictions = calculate_candidate_confidence(target, candidate)
    assert score >= 0.82
    assert band == "HIGH"
    assert len(signals) == 7
    assert len(contradictions) == 0

def test_contradiction_penalty_deduction():
    target = {"name": "Alex Vance", "organization": "CyberShield Labs"}
    candidate = {
        "display_name": "Alexander Vance",
        "primary_organization": "CyberShield Labs",
        "image_similarity_score": 0.90,
        "profiles": [{"username": "alexvance"}],
        "contradictions": [
            {"penalty": -0.25, "reason": "Concurrent incompatible full-time role", "severity": "CRITICAL"}
        ],
    }

    score, band, signals, contradictions = calculate_candidate_confidence(target, candidate)
    assert len(contradictions) == 1
    # Check that band reflects ambiguous split or penalty impact
    assert band in ["AMBIGUOUS_SPLIT", "MEDIUM", "LOW"]
