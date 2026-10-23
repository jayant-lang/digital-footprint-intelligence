import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.abspath("backend"))

from app.services.real_search import RealSearchService

async def test():
    data = await RealSearchService.discover_real_footprint("Ratan Tata")
    cand = data["candidates"][0]
    print("=== CANDIDATE ===")
    print("Name:", cand["display_name"])
    print("Org:", cand["primary_organization"])
    print("Role:", cand["primary_role"])
    
    print(f"\n=== PROFILES ({len(cand['profiles'])}) ===")
    for p in cand["profiles"]:
        print(f"[{p['platform']}] {p['display_name']} -> URL: {p['profile_url']} | User: {p['username']} | Bio: {p.get('public_bio', '')[:70]}")
        
    print(f"\n=== ACTIVITIES & EVIDENCE ({len(cand['activities'])}) ===")
    for a in cand["activities"]:
        print(f"[{a['claim_type']}] {a['title']} -> URL: {a['evidence_url']} (Org: {a['organization_name']})")

asyncio.run(test())
