from app.services.resolution import evaluate_identity_collision

def test_homonym_collision_detection():
    # Two individuals named Alex Vance in completely different fields and locations
    person_a = {
        "display_name": "Alexander Vance",
        "primary_organization": "CyberShield Labs",
        "location": "Seattle, WA",
    }
    person_b = {
        "display_name": "Alex Vance",
        "primary_organization": "SoundScape Acoustics",
        "location": "Austin, TX",
    }

    is_same, status, conflicts = evaluate_identity_collision(person_a, person_b)
    assert not is_same
    assert status == "AMBIGUOUS_SPLIT"
    assert len(conflicts) >= 1
    # Verify organizational conflict is identified
    conflict_types = [c["type"] for c in conflicts]
    assert "ORGANIZATIONAL_CONFLICT" in conflict_types

def test_corroborated_merge_allowance():
    # Same person with matching organization
    person_a = {
        "display_name": "Dr. Alexander Vance",
        "primary_organization": "CyberShield Labs",
        "location": "Seattle, WA",
    }
    person_b = {
        "display_name": "Alex Vance",
        "primary_organization": "CyberShield Labs",
        "location": "Seattle, WA",
    }

    is_same, status, conflicts = evaluate_identity_collision(person_a, person_b)
    assert is_same
    assert status == "MERGE"
    assert len(conflicts) == 0
