import asyncio
import urllib.parse
import httpx
from bs4 import BeautifulSoup
import re
import base64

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

async def search_murari():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
        for q in [
            "Murari Dundra linkedin",
            "site:linkedin.com/in Murari Dundra",
            "\"Murari Dundra\"",
        ]:
            url = f"https://www.bing.com/search?q={urllib.parse.quote(q)}"
            r = await client.get(url)
            soup = BeautifulSoup(r.text, "html.parser")
            print(f"\n=== Query: {q} ===")
            for item in soup.select("li.b_algo"):
                h2 = item.find("h2")
                a = item.find("a")
                p = item.find("p") or item.select_one("div.b_caption")
                if a and a.get("href"):
                    real_url = decode_bing_url(a["href"])
                    print("  Result:", real_url)
                    if h2:
                        print("    Title:", h2.text)
                    if p:
                        print("    Snippet:", p.text[:120])

asyncio.run(search_murari())
