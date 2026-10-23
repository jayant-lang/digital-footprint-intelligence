import urllib.request
import urllib.parse
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
}

def search_yahoo(q):
    print(f"\n=== YAHOO: {q} ===")
    url = f"https://search.yahoo.com/search?p={urllib.parse.quote(q)}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            soup = BeautifulSoup(resp.read(), 'html.parser')
            for li in soup.find_all('div', class_='compText')[:4]:
                print('TEXT:', li.text.strip())
            for h in soup.find_all('h3')[:4]:
                a = h.find('a')
                if a:
                    print('H3:', a.text.strip(), '| LINK:', a.get('href', ''))
    except Exception as e:
        print('Error:', e)

queries = [
    '"Tushar Tyagi" "Raj Kumar Goel"',
    '"Tushar Tyagi" "RKGIT"',
    '"Tushar Tyagi" "Mission AI"',
    '"Tushar Tyagi" "Muradnagar"',
    'site:linkedin.com/in "Tushar Tyagi" "RKGIT"',
    'site:linkedin.com/in "Tushar Tyagi" "Mission"',
    'site:github.com "Tushar Tyagi" RKGIT',
]

for q in queries:
    search_yahoo(q)
