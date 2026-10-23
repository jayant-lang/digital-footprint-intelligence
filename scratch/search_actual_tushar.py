import urllib.request
import urllib.parse
import re
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
}

def search_ddg(query):
    print(f"\n=== DDG: {query} ===")
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            soup = BeautifulSoup(r.read(), 'html.parser')
            results = soup.find_all('div', class_='result')
            print(f"Found {len(results)} results")
            for res in results[:5]:
                t = res.find('a', class_='result__snippet')
                title = res.find('a', class_='result__url')
                snippet = t.text.strip() if t else ''
                href = title['href'] if title else ''
                print('LINK:', href)
                print('SNIPPET:', snippet[:200])
                print('---')
    except Exception as e:
        print('Error:', e)

def search_bing(query):
    print(f"\n=== BING: {query} ===")
    url = f"https://www.bing.com/search?q={urllib.parse.quote(query)}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            soup = BeautifulSoup(r.read(), 'html.parser')
            li_tags = soup.find_all('li', class_='b_algo')
            print(f"Found {len(li_tags)} results")
            for item in li_tags[:5]:
                h2 = item.find('h2')
                p = item.find('p')
                link = h2.find('a')['href'] if h2 and h2.find('a') else ''
                print('TITLE:', h2.text.strip() if h2 else '')
                print('LINK:', link)
                print('SNIPPET:', p.text.strip() if p else '')
                print('---')
    except Exception as e:
        print('Error:', e)

queries = [
    '"Tushar Tyagi" "Raj Kumar Goel"',
    '"Tushar Tyagi" "RKGIT"',
    '"Tushar Tyagi" "Mission AI"',
    'site:linkedin.com/in "Tushar Tyagi" "Raj Kumar Goel"',
    'site:linkedin.com/in "Tushar Tyagi" "RKGIT"',
    'site:linkedin.com/in "Tushar Tyagi" "Mission AI"',
    '"Tushar Tyagi" "Muradnagar"',
    '"Tushar Tyagi" "Senior Consultant" AI',
]

for q in queries:
    search_bing(q)
    search_ddg(q)
