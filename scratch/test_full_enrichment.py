import asyncio
import base64
import json
import re
import urllib.parse
import httpx
from bs4 import BeautifulSoup

def decode_bing_url(bing_href: str) -> str:
    if not bing_href:
        return ""
    m = re.search(r"u=a1([a-zA-Z0-9_\-]+)", bing_href)
    if m:
        try:
            b64 = m.group(1)
            b64 += "=" * (-len(b64) % 4)
            return base64.urlsafe_b64decode(b64).decode("utf-8", errors="ignore")
        except Exception:
            pass
    return bing_href

async def search_linkedin_profile(name: str) -> dict:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    url = f"https://www.bing.com/search?q={urllib.parse.quote('site:linkedin.com/in ' + name)}"
    try:
        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=8.0) as client:
            resp = await client.get(url)
            soup = BeautifulSoup(resp.text, "html.parser")
            for item in soup.select("li.b_algo"):
                h2 = item.find("h2")
                a = item.find("a")
                p = item.find("p") or item.select_one("div.b_caption")
                if a and a.get("href"):
                    real_url = decode_bing_url(a["href"])
                    if "linkedin.com/in/" in real_url:
                        t = h2.text if h2 else ""
                        # Verify the title contains the target name tokens
                        name_parts = [p.lower() for p in name.split() if len(p) > 2]
                        if any(np in t.lower() for np in name_parts):
                            return {
                                "found": True,
                                "url": real_url,
                                "title": t.replace("- LinkedIn", "").replace("| LinkedIn", "").strip(),
                                "snippet": p.text.strip() if p else "",
                            }
    except Exception as e:
        print(f"LI search error: {e}")
    return {"found": False}

async def search_youtube_official_channel(name: str) -> dict:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(name)}"
    try:
        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=8.0) as client:
            r = await client.get(url)
            m = re.search(r"var ytInitialData\s*=\s*(\{.+?\});</script>", r.text)
            if m:
                data = json.loads(m.group(1))
                def find_channels(obj):
                    if isinstance(obj, dict):
                        for k, v in obj.items():
                            if k == "channelRenderer":
                                yield v
                            else:
                                yield from find_channels(v)
                    elif isinstance(obj, list):
                        for item in obj:
                            yield from find_channels(item)

                for ch in find_channels(data):
                    ctitle = ch.get("title", {}).get("simpleText", "")
                    cid = ch.get("channelId", "")
                    nav = ch.get("navigationEndpoint", {}).get("browseEndpoint", {}).get("canonicalBaseUrl", "")
                    # Match name tokens
                    if name.lower() in ctitle.lower() or ctitle.lower() in name.lower():
                        ch_url = f"https://www.youtube.com{nav}" if nav else f"https://www.youtube.com/channel/{cid}"
                        return {
                            "found": True,
                            "title": ctitle,
                            "channel_id": cid,
                            "url": ch_url,
                        }
    except Exception as e:
        print(f"YT search error: {e}")
    return {"found": False}

async def fetch_wikidata_and_extlinks(name: str, wiki_slug: str):
    headers = {"User-Agent": "FootprintOSINT/1.0 (contact: research@footprint.local)"}
    result = {
        "twitter": None,
        "instagram": None,
        "youtube_channel": None,
        "official_website": None,
        "extlinks": [],
    }
    try:
        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
            api_url = f"https://en.wikipedia.org/w/api.php?action=query&prop=pageprops|extlinks&titles={urllib.parse.quote(wiki_slug)}&ellimit=300&format=json"
            r = await client.get(api_url)
            pages = r.json().get("query", {}).get("pages", {})
            if not pages:
                return result
            page = list(pages.values())[0]
            qid = page.get("pageprops", {}).get("wikibase_item")
            extlinks = [x["*"] for x in page.get("extlinks", [])]
            result["extlinks"] = extlinks

            if qid:
                w_res = await client.get(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json")
                claims = w_res.json().get("entities", {}).get(qid, {}).get("claims", {})
                
                # P2002: Twitter
                if claims.get("P2002"):
                    tw_val = claims["P2002"][0]["mainsnak"]["datavalue"]["value"]
                    result["twitter"] = tw_val
                # P2003: Instagram
                if claims.get("P2003"):
                    ig_val = claims["P2003"][0]["mainsnak"]["datavalue"]["value"]
                    result["instagram"] = ig_val
                # P2397: YouTube channel
                if claims.get("P2397"):
                    yt_val = claims["P2397"][0]["mainsnak"]["datavalue"]["value"]
                    result["youtube_channel"] = f"https://www.youtube.com/channel/{yt_val}"
                # P856: Official website
                if claims.get("P856"):
                    web_val = claims["P856"][0]["mainsnak"]["datavalue"]["value"]
                    result["official_website"] = web_val
    except Exception as e:
        print(f"Wikidata error: {e}")
    return result

async def main():
    for name, slug in [("Ratan Tata", "Ratan_Tata"), ("Satya Nadella", "Satya_Nadella"), ("Linus Torvalds", "Linus_Torvalds")]:
        print(f"\n=================== {name} ===================")
        li_task = search_linkedin_profile(name)
        yt_task = search_youtube_official_channel(name)
        wiki_task = fetch_wikidata_and_extlinks(name, slug)

        li_res, yt_res, wiki_res = await asyncio.gather(li_task, yt_task, wiki_task)
        print("LinkedIn:", li_res)
        print("YouTube Channel:", yt_res or wiki_res.get("youtube_channel"))
        print("Twitter/X:", wiki_res.get("twitter"))
        print("Instagram:", wiki_res.get("instagram"))
        print("Official Website:", wiki_res.get("official_website"))
        
        # Match sample extlinks
        exts = wiki_res.get("extlinks", [])
        print(f"Total extlinks: {len(exts)}")
        for e in exts:
            if any(dom in e for dom in ["tata.com", "gov.au", "gov.uk", "cornell.edu", "harvard", "bloomberg", "forbes"]):
                print("  Authoritative external link:", e)

asyncio.run(main())
