import asyncio
import httpx
import re
import json

async def test_yt_for(name: str):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=8.0) as client:
        r = await client.get(f"https://www.youtube.com/results?search_query={name.replace(' ', '+')}")
        m = re.search(r"var ytInitialData\s*=\s*(\{.+?\});</script>", r.text)
        print(f"\n=== YouTube check for '{name}' ===")
        if m:
            data = json.loads(m.group(1))
            def find_keys(obj, target):
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        if k == target:
                            yield v
                        else:
                            yield from find_keys(v, target)
                elif isinstance(obj, list):
                    for item in obj:
                        yield from find_keys(item, target)

            channels = list(find_keys(data, "channelRenderer"))
            if not channels:
                print("  No official channel found.")
            for ch in channels:
                title = ch.get("title", {}).get("simpleText")
                cid = ch.get("channelId")
                nav = ch.get("navigationEndpoint", {}).get("browseEndpoint", {}).get("canonicalBaseUrl")
                subs = ch.get("videoCountText", {}).get("simpleText") or ch.get("subscriberCountText", {}).get("simpleText")
                print(f"  Channel: Title='{title}', ID='{cid}', URL='https://www.youtube.com{nav}', Subs='{subs}'")
        else:
            print("ytInitialData not found.")

async def main():
    for name in ["Ratan Tata", "Satya Nadella", "Linus Torvalds", "Sundar Pichai"]:
        await test_yt_for(name)

asyncio.run(main())
