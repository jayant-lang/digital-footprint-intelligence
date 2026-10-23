import asyncio
import sys
import os

sys.path.insert(0, os.path.abspath("backend"))
from app.services.real_search import RealSearchService

async def test():
    for name in ["Linus Torvalds", "Satya Nadella"]:
        print(f"\n=================== {name} ===================")
        data = await RealSearchService.discover_real_footprint(name)
        cand = data["candidates"][0]
        print("Candidate Org:", cand["primary_organization"])
        print("Candidate Role:", cand["primary_role"])
        print(f"Profiles ({len(cand['profiles'])}):")
        for p in cand["profiles"]:
            print(f"  [{p['platform']}] {p['display_name']} -> {p['profile_url']} ({p.get('public_bio', '')[:50]})")
        print(f"Evidence ({len(cand['activities'])}):")
        for a in cand["activities"][:5]:
            print(f"  [{a['claim_type']}] {a['title']} -> {a['evidence_url']}")

asyncio.run(test())
