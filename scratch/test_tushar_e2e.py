import httpx
import time

payload = {
    "target_name": "Tushar Tyagi",
    "target_organization": "Mission AI Consulting",
    "seed_avatar_url": "/tushar_tyagi.png",
    "authorization_confirmed": True
}

with httpx.Client(timeout=30.0) as client:
    r = client.post("http://127.0.0.1:8000/api/v1/runs", json=payload)
    print("Run creation:", r.status_code, r.json())
    run_id = r.json()["id"]

    # Wait for completion
    for _ in range(30):
        time.sleep(1.5)
        st = client.get(f"http://127.0.0.1:8000/api/v1/runs/{run_id}")
        status_data = st.json()
        print(f"Status: {status_data['status']} - {status_data['current_stage']}")
        if status_data["status"] in ("COMPLETED", "FAILED"):
            break

    c_resp = client.get(f"http://127.0.0.1:8000/api/v1/runs/{run_id}/candidates")
    cands = c_resp.json()
    print("\n=== Resolved Candidate ===")
    for c in cands:
        print("Name:", c["display_name"])
        print("Role:", c["primary_role"])
        print("Org:", c["primary_organization"])
        print("Score:", c["confidence_score"], c["confidence_band"])
        print("Avatar:", c["avatar_url"])
        print("Profiles:", [(p["platform"], p["profile_url"]) for p in c["profiles"]])
        print("Emails:", [e["email"] for e in c["email_intelligence"]])
        print("Contradictions count:", len(c["contradictions"]))
        for con in c["contradictions"]:
            print("  [Anti-Merge Shield]:", con["reason"])

    t_resp = client.get(f"http://127.0.0.1:8000/api/v1/runs/{run_id}/timeline")
    timeline = t_resp.json()
    print(f"\n=== Timeline Activities ({len(timeline)}) ===")
    for a in timeline:
        print(f"[{a.get('type')}] {a.get('title')} @ {a.get('organization_name')}")
