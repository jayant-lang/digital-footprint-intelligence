import httpx
import json

BASE = "http://127.0.0.1:8000/api/v1"
run_id = "daa7b209-59c9-442d-9842-3ee3a93c788a"

print("\n=== Fetching Candidates & Embedded Profiles ===")
c_resp = httpx.get(f"{BASE}/runs/{run_id}/candidates", timeout=5.0).json()
for cand in c_resp:
    print(f"Candidate: {cand['display_name']}")
    print(f"Role: {cand['primary_role']}")
    print(f"Org: {cand['primary_organization']}")
    print(f"Avatar: {cand['avatar_url']}")
    print(f"Net Score: {cand['confidence_score']} ({cand['confidence_band']})")
    
    print("\n--- Profiles ---")
    for p in cand.get("profiles", []):
        print(f"[{p['platform']}] {p.get('display_name')} -> {p.get('profile_url')}")
        print(f"  Bio: {p.get('public_bio')}")
        print(f"  Avatar: {p.get('avatar_url', '')[:65]}...")

    print("\n--- Email Intelligence ---")
    for e in cand.get("email_intelligence", []):
        print(f"  {e['email']} ({e['email_type']}, MX: {e.get('mx_valid')})")

    print("\n--- Org Verification ---")
    ov = cand.get("org_verification") or {}
    print(f"  Org: {ov.get('organization')}, Verified: {ov.get('is_verified')}, Status: {ov.get('status')}")
    for ev in ov.get("evidence", []):
        print(f"    - {ev}")

print("\n=== Fetching Conflicts & Contradictions ===")
conf_resp = httpx.get(f"{BASE}/runs/{run_id}/conflicts", timeout=5.0).json()
print("Conflicts count:", conf_resp.get("conflicts_count"))
for conf in conf_resp.get("conflicts", []):
    print("Candidate:", conf["candidate_name"])
    print("Reasoning:", conf["reasoning"])
    for cd in conf.get("contradictions", []):
        print(f"  - [{cd.get('severity')}] {cd.get('penalty')}: {cd.get('reason')}")

print("\n=== Fetching Activities Timeline ===")
act_resp = httpx.get(f"{BASE}/runs/{run_id}/timeline", timeout=5.0).json()
for act in act_resp.get("events", []):
    print(f"  Activity: {act['title']} @ {act.get('organization_name')} ({act.get('start_date')} - {act.get('end_date')})")
    print(f"    Claim: {act.get('claim_reference')} | URL: {act.get('evidence_url')}")

print("\n=== Done ===")
