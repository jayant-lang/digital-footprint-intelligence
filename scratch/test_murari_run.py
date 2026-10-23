import asyncio
import sys
import os

sys.path.insert(0, os.path.abspath("backend"))
from app.services.real_search import RealSearchService

async def test():
    data = await RealSearchService.discover_real_footprint("Murari Dundra")
    cand = data["candidates"][0]
    print("Cand Name:", cand["display_name"])
    print("Cand Org:", cand["primary_organization"])
    print("Cand Role:", cand["primary_role"])
    print("Profiles:", len(cand["profiles"]))
    for p in cand["profiles"]:
        print(f"  [{p['platform']}] {p['display_name']} -> {p['profile_url']} | User: {p['username']}")
    print("Evidence:", len(cand["activities"]))
    for a in cand["activities"]:
        print(f"  [{a['claim_type']}] {a['title']} -> {a['evidence_url']}")

asyncio.run(test())
