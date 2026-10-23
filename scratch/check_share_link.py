import httpx
import re

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}
with httpx.Client(headers=headers, follow_redirects=True, timeout=12.0) as client:
    r = client.get("https://share.google/Z9Q37BIPNadayP349")
    print("Final URL:", r.url)
    print("Status code:", r.status_code)
    urls = re.findall(r"https?://[^\s\"\'\<\>]+", r.text)
    for u in urls:
        if "linkedin" in u:
            print("Found LinkedIn URL:", u)
    m_title = re.search(r"<title>([^<]+)</title>", r.text)
    if m_title:
        print("Page Title:", m_title.group(1))
    print("HTML excerpt:", r.text[:800])
