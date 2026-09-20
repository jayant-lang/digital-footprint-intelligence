import re
import unicodedata
from typing import List, Optional, Set
from urllib.parse import urlparse

# Common titles and honorifics
HONORIFICS = {
    "dr", "dr.", "mr", "mr.", "ms", "ms.", "mrs", "mrs.", "prof", "prof.",
    "phd", "cissp", "cism", "ceh", "md", "esq", "jr", "sr", "ii", "iii"
}

# Corporate suffixes to strip for canonical comparison
CORP_SUFFIXES = {
    "inc", "inc.", "llc", "ltd", "ltd.", "corp", "corp.", "corporation",
    "technologies", "tech", "security", "labs", "systems", "group", "co", "co."
}

def normalize_name(raw_name: str) -> str:
    """
    Normalizes a personal name:
    - Removes honorifics, titles, and certifications ('Dr.', 'PhD', 'CISSP')
    - Strips accents and diacritics
    - Normalizes middle initials: 'John A. Doe' -> 'john doe'
    - Lowercases and collapses multiple whitespaces
    """
    if not raw_name:
        return ""

    # Normalize unicode characters (e.g. café -> cafe)
    text = unicodedata.normalize("NFKD", raw_name).encode("ascii", "ignore").decode("utf-8")
    text = text.lower().strip()

    # Remove commas, brackets, and quotes
    text = re.sub(r"[\(\)\[\]\"',]", " ", text)

    # Tokenize
    tokens = text.split()
    filtered = []
    for token in tokens:
        clean_token = token.rstrip(".")
        if clean_token not in HONORIFICS and len(clean_token) > 0:
            # Drop single-letter middle initials if followed by last name
            if len(clean_token) == 1 and len(tokens) > 2:
                continue
            filtered.append(clean_token)

    return " ".join(filtered)

def normalize_username(raw_username: str) -> str:
    """
    Normalizes a username / handle:
    - Strips leading '@'
    - Removes punctuation characters (dots, hyphens, underscores)
    - Lowercases: 'John.Doe_99' -> 'johndoe99'
    """
    if not raw_username:
        return ""
    clean = raw_username.lstrip("@").lower().strip()
    return re.sub(r"[\._\-\+]", "", clean)

def normalize_domain(raw_url_or_domain: str) -> str:
    """
    Normalizes a domain or URL:
    - Extracts hostname
    - Strips 'www.' and leading protocols
    - Lowercases and trims
    """
    if not raw_url_or_domain:
        return ""
    
    url = raw_url_or_domain.strip().lower()
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname or ""
        if hostname.startswith("www."):
            hostname = hostname[4:]
        return hostname
    except Exception:
        return raw_url_or_domain.strip().lower()

def normalize_organization(raw_org: str) -> str:
    """
    Normalizes an organization name:
    - Strips corporate legal suffixes ('Inc.', 'LLC', 'Corp')
    - Lowercases and collapses whitespace
    """
    if not raw_org:
        return ""
    
    text = raw_org.lower().strip()
    text = re.sub(r"[,.]", " ", text)
    tokens = text.split()
    filtered = [t for t in tokens if t not in CORP_SUFFIXES]
    return " ".join(filtered) if filtered else text

# ------------------------------------------------------------------------------
# String Similarity Metrics: Jaro-Winkler & Levenshtein
# ------------------------------------------------------------------------------
def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

def jaro_winkler_similarity(s1: str, s2: str, p: float = 0.1) -> float:
    """
    Computes Jaro-Winkler string similarity (0.0 to 1.0).
    Favors strings that match from the beginning (prefix bonus).
    """
    if s1 == s2:
        return 1.0
    if not s1 or not s2:
        return 0.0

    len1, len2 = len(s1), len(s2)
    max_dist = max(len1, len2) // 2 - 1
    if max_dist < 0:
        max_dist = 0

    s1_matches = [False] * len1
    s2_matches = [False] * len2

    matches = 0
    for i in range(len1):
        start = max(0, i - max_dist)
        end = min(i + max_dist + 1, len2)
        for j in range(start, end):
            if s2_matches[j]:
                continue
            if s1[i] != s2[j]:
                continue
            s1_matches[i] = True
            s2_matches[j] = True
            matches += 1
            break

    if matches == 0:
        return 0.0

    transpositions = 0
    k = 0
    for i in range(len1):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1

    transpositions /= 2

    jaro = (matches / len1 + matches / len2 + (matches - transpositions) / matches) / 3.0

    # Prefix bonus (up to 4 characters)
    prefix = 0
    for i in range(min(4, min(len1, len2))):
        if s1[i] == s2[i]:
            prefix += 1
        else:
            break

    return min(1.0, jaro + prefix * p * (1.0 - jaro))
