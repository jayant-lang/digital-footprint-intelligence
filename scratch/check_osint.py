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

async def main():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
        # Check LinkedIn search on Bing
        url = "https://www.bing.com/search?q=" + urllib.parse.quote('"Ratan Tata" site:linkedin.com/in')
        r = await client.get(url)
        soup = BeautifulSoup(r.text, "html.parser")
        for item in soup.select("li.b_algo"):
            h2 = item.find("h2")
            a = item.find("a")
            snippet = item.find("p") or item.select_one("div.b_caption")
            if a and a.get("href"):
                real_url = decode_bing_url(a["href"])
                print("LI Bing Result:", real_url, " | ", h2.text if h2 else "", " | ", snippet.text[:80] if snippet else "")

        # Check YouTube search for channel
        # e.g. "Ratan Tata" channel or Satya Nadella channel
        for name in ["Ratan Tata", "Satya Nadella", "Linus Torvalds"]:
            yt_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(name)}&sp=EgIQAg%253D%253D" # sp=EgIQAg%3D%3D is filter for 'Channel' in YouTube!
            r_yt = await client.get(yt_url)
            # Find channel handles or urls
            ch_links = re.findall(r'\"canonicalBaseUrl\":\"(\/@?[^\"]+)\"', r_yt.text)
            ch_titles = re.findall(r'\"channelRenderer\":\{\"channelId\":\"[^\"]+\",\"title\":\{\"simpleText\":\"([^\"]+)\"', r_yt.text)
            print(f"\nYouTube Channels for {name}:")
            print("  Base URLs:", set(ch_links[:5]))
            print("  Titles:", set(ch_titles[:5]))

asyncio.run(main())
