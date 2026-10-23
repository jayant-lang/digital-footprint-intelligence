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

async def test_li_query():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=8.0) as client:
        for q in [
            'Ratan Tata linkedin',
            'Satya Nadella linkedin',
            'Sundar Pichai linkedin',
        ]:
            url = f"https://www.bing.com/search?q={urllib.parse.quote(q)}"
            resp = await client.get(url)
            soup = BeautifulSoup(resp.text, "html.parser")
            print(f"\nResults for '{q}':")
            found = False
            for item in soup.select("li.b_algo"):
                h2 = item.find("h2")
                a = item.find("a")
                if a and a.get("href"):
                    real_url = decode_bing_url(a["href"])
                    if "linkedin.com" in real_url:
                        print("  MATCH:", real_url, " | ", h2.text if h2 else "")
                        found = True
            if not found:
                print("  No LinkedIn match found in top Bing results.")

asyncio.run(test_li_query())
