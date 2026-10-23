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

async def test():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=8.0) as client:
        for name in ["Ratan Tata", "Linus Torvalds", "Sundar Pichai", "Satya Nadella"]:
            q = f"site:linkedin.com/in {name}"
            url = f"https://www.bing.com/search?q={urllib.parse.quote(q)}"
            r = await client.get(url)
            soup = BeautifulSoup(r.text, "html.parser")
            print(f"=== Results for {name} ===")
            found = False
            for item in soup.select("li.b_algo"):
                h2 = item.find("h2")
                a = item.find("a")
                if a and a.get("href"):
                    u = decode_bing_url(a["href"])
                    if "linkedin.com/in/" in u:
                        title_str = h2.text if h2 else ""
                        print(f"  MATCH: {u} | {title_str}")
                        found = True
                        break
            if not found:
                print("  [CANNOT FIND: No verified public profile found on LinkedIn]")

asyncio.run(test())
