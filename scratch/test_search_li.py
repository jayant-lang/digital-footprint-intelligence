import asyncio
import urllib.parse
import httpx
from bs4 import BeautifulSoup
import re

async def test_search():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=8.0) as client:
        # 1. DuckDuckGo HTML
        q = urllib.parse.quote('Ratan Tata site:linkedin.com/in')
        r_ddg = await client.get(f"https://html.duckduckgo.com/html/?q={q}")
        print("DDG status:", r_ddg.status_code)
        soup_ddg = BeautifulSoup(r_ddg.text, "html.parser")
        for a in soup_ddg.select(".result__url"):
            print("DDG link:", a.text.strip())

        # 2. Yahoo search
        r_yahoo = await client.get(f"https://search.yahoo.com/search?p={q}")
        print("Yahoo status:", r_yahoo.status_code)
        soup_yahoo = BeautifulSoup(r_yahoo.text, "html.parser")
        for a in soup_yahoo.select("h3 a"):
            href = a.get("href", "")
            print("Yahoo link:", href, a.text)

asyncio.run(test_search())
