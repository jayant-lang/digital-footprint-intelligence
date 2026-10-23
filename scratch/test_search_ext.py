import asyncio
import urllib.parse
import httpx
from bs4 import BeautifulSoup
import re

async def test_engines():
    headers = {
        "User-Agent": "FootprintOSINT/1.0 (contact: research@footprint.local)"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
        # Test Wikipedia page external links directly
        try:
            api_url = "https://en.wikipedia.org/w/api.php?action=query&prop=extlinks&titles=Ratan_Tata&ellimit=500&format=json"
            r_ext = await client.get(api_url)
            links = r_ext.json().get("query", {}).get("pages", {})
            page = list(links.values())[0]
            exts = [x["*"] for x in page.get("extlinks", [])]
            print(f"Total Wikipedia extlinks for Ratan Tata: {len(exts)}")
            for l in exts:
                if any(dom in l.lower() for dom in ["tata.com", "bloomberg", "forbes", "linkedin", "twitter", "x.com", "cornell", "harvard", "reuters", "gov"]):
                    print("  Key Extlink:", l)
        except Exception as e:
            print("Extlinks err:", e)

        # Test Wikidata entity properties for Ratan Tata (Q333460) and Satya Nadella (Q7426870) and Linus Torvalds (Q34253)
        for qid, p_name in [("Q333460", "Ratan Tata"), ("Q7426870", "Satya Nadella"), ("Q34253", "Linus Torvalds")]:
            w_res = await client.get(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json")
            w_data = w_res.json()
            entity = w_data.get("entities", {}).get(qid, {})
            claims = entity.get("claims", {})
            print(f"\nWikidata for {p_name} ({qid}):")
            for prop, label in [
                ("P2002", "Twitter/X handle"),
                ("P2003", "Instagram handle"),
                ("P2397", "YouTube channel ID"),
                ("P4264", "LinkedIn personal ID"),
                ("P856", "Official website"),
                ("P108", "Employer"),
                ("P69", "Educated at"),
                ("P166", "Award received"),
            ]:
                cl = claims.get(prop)
                if cl:
                    vals = []
                    for c in cl[:3]:
                        val_obj = c.get("mainsnak", {}).get("datavalue", {}).get("value")
                        if isinstance(val_obj, dict) and "id" in val_obj:
                            vals.append(val_obj["id"])
                        else:
                            vals.append(str(val_obj))
                    print(f"  {label} ({prop}):", ", ".join(vals))
                else:
                    print(f"  {label} ({prop}): [NOT FOUND]")

asyncio.run(test_engines())
