import asyncio
import httpx
import json

async def test_e2e():
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Create a new real run for Ratan Tata
        payload = {
            "target_name": "Ratan Tata",
            "authorization_confirmed": True
        }
        res = await client.post("http://127.0.0.1:8000/api/v1/runs", json=payload)
        assert res.status_code == 201, f"Failed to create run: {res.text}"
        run_data = res.json()
        run_id = run_data["id"]
        print(f"Created Run ID: {run_id}")

        # Wait for run to complete
        for _ in range(25):
            await asyncio.sleep(1.0)
            st_res = await client.get(f"http://127.0.0.1:8000/api/v1/runs/{run_id}")
            st = st_res.json().get("status")
            print(f"Run status: {st}")
            if st == "COMPLETED":
                break

        # Fetch Candidates & Profiles
        cand_res = await client.get(f"http://127.0.0.1:8000/api/v1/runs/{run_id}/candidates")
        candidates = cand_res.json()
        print(f"\nDiscovered {len(candidates)} Candidates:")
        for c in candidates:
            print(f"Candidate: {c['display_name']} | Role: {c['primary_role']} | Org: {c['primary_organization']}")
            print(f"Profiles ({len(c['profiles'])}):")
            for p in c["profiles"]:
                print(f"  [{p['platform']}] {p['display_name']} -> {p['profile_url']} | User: {p['username']} | Bio: {p.get('public_bio')}")

        # Fetch Evidence
        ev_res = await client.get(f"http://127.0.0.1:8000/api/v1/runs/{run_id}/evidence")
        evidence = ev_res.json()
        print(f"\nDiscovered {len(evidence)} Evidence Records:")
        for e in evidence:
            print(f"  [{e['claim_type']}] {e['claim_reference']} -> URL: {e['evidence_url']}")

asyncio.run(test_e2e())
