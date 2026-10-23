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

async def test_li_candidates():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=8.0) as client:
        for name in ["Satya Nadella", "Linus Torvalds", "Ratan Tata", "Sam Altman", "Jayant Tyagi"]:
            # Query Bing
            url = f"https://www.bing.com/search?q={urllib.parse.quote(name + ' linkedin profile')}"
            resp = await client.get(url)
            soup = BeautifulSoup(resp.text, "html.parser")
            li_url = None
            title = ""
            for item in soup.select("li.b_algo"):
                h2 = item.find("h2")
                a = item.find("a")
                if a and a.get("href"):
                    u = decode_bing_url(a["href"])
                    if "linkedin.com/in/" in u:
                        li_url = u
                        title = h2.text if h2 else ""
                        break
            # Also test candidate url directly: linkedin.com/in/{clean_name}
            print(f"LinkedIn for {name}:")
            if li_url:
                print(f"  Found via search: {li_url} ({title})")
            else:
                print("  Not found via search. Candidate check:")
                handle = name.lower().replace(" ", "")
                can_url = f"https://www.linkedin.com/in/{handle}"
                try:
                    c_resp = await client.get(can_url, timeout=5.0)
                    print(f"    {can_url} -> status {c_resp.status_code}")
                except Exception as e:
                    print(f"    {can_url} -> error {e}")

asyncio.run(test_li_candidates())
