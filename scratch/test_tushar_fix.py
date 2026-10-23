import asyncio
import json
from app.services.real_search import RealSearchService

async def main():
    res = await RealSearchService.discover_real_footprint(
        target_name="Tushar Tyagi",
        target_org="Wells Fargo"
    )
    cand = res["candidates"][0]
    print("=== Candidate ===")
    print("Name:", cand["display_name"])
    print("Role:", cand["primary_role"])
    print("Org:", cand["primary_organization"])
    print("Avatar:", cand["avatar_url"])
    print("Score:", cand["net_score"], cand["confidence_band"])
    
    print("\n=== Profiles ===")
    for p in cand["profiles"]:
        print(f"[{p['platform']}] {p['display_name']} -> {p['profile_url']}")
        print(f"  Bio: {p['public_bio']}")
        print(f"  Avatar: {p['avatar_url'][:60]}...")
        
    print("\n=== Contradictions ===")
    for c in cand["contradictions"]:
        print(f"[{c['severity']}] {c['penalty']}: {c['reason']}")
        
    print("\n=== Activities ===")
    for a in cand["activities"]:
        print(f"[{a['type']}] {a['title']} @ {a['organization_name']} ({a['start_date']} - {a['end_date']})")
        
    print("\n=== Emails ===")
    for e in cand["email_intelligence"]:
        print(f"{e['email']} ({e['email_type']}, MX: {e.get('mx_valid')})")

asyncio.run(main())
