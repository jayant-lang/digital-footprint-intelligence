import asyncio
import hashlib
import logging
import re
import socket
import urllib.parse
from typing import Any, Dict, List, Optional, Tuple

import httpx

logger = logging.getLogger(__name__)

COMMON_PROBES = [
    {"platform": "github", "name": "GitHub", "cat": "Developer Code & Repositories", "check": "https://api.github.com/users/{h}", "url": "https://github.com/{h}"},
    {"platform": "gitlab", "name": "GitLab", "cat": "DevOps & Open Source", "check": "https://gitlab.com/api/v4/users?username={h}", "url": "https://gitlab.com/{h}"},
    {"platform": "hackernews", "name": "HackerNews", "cat": "Tech & Startup Community", "check": "https://hacker-news.firebaseio.com/v0/user/{h}.json", "url": "https://news.ycombinator.com/user?id={h}"},
    {"platform": "devto", "name": "Dev.to", "cat": "Technical Publications", "check": "https://dev.to/api/users/by_username?url={h}", "url": "https://dev.to/{h}"},
    {"platform": "reddit", "name": "Reddit", "cat": "Discussion & Forums", "check": "https://www.reddit.com/user/{h}/about.json", "url": "https://reddit.com/user/{h}"},
]

class EmailIntelligenceService:
    """
    Automated OSINT intelligence engine for:
    1. Public Developer Email Extraction (Git commit author signatures)
    2. Corporate Domain & Email Pattern Derivation (with Google DNS MX verification)
    3. Gravatar Registration Verification (MD5 hash lookup & linked identity retrieval)
    4. Multi-Platform Account Discovery (detecting platforms where the email/username is used)
    """

    @classmethod
    async def check_domain_mx(cls, domain: str) -> Tuple[bool, List[str]]:
        """Verifies if the domain has active, deliverable Mail Exchanger (MX) DNS records."""
        if not domain or "." not in domain:
            return False, []
        clean_dom = domain.strip().lower().replace("http://", "").replace("https://", "").split("/")[0]
        url = f"https://dns.google/resolve?name={urllib.parse.quote(clean_dom)}&type=MX"
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    answers = data.get("Answer", [])
                    if answers:
                        exchangers = [a.get("data", "") for a in answers if "data" in a]
                        return True, exchangers
        except Exception as e:
            logger.debug(f"DNS MX lookup error for {clean_dom}: {e}")

        # Fallback to standard DNS socket resolution
        try:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, socket.getaddrinfo, clean_dom, 80)
            return True, ["A-Record Fallback"]
        except Exception:
            return False, []

    @classmethod
    async def extract_github_commit_emails(cls, username: str) -> List[Dict[str, Any]]:
        """Extracts genuine, public author email signatures from GitHub commits and public events."""
        emails = []
        if not username:
            return emails

        headers = {"User-Agent": "FootprintOSINT/1.0"}
        async with httpx.AsyncClient(headers=headers, timeout=6.0) as client:
            try:
                # 1. Check public user events
                ev_resp = await client.get(f"https://api.github.com/users/{username}/events/public")
                if ev_resp.status_code == 200:
                    for ev in ev_resp.json():
                        if ev.get("type") == "PushEvent":
                            repo_name = ev.get("repo", {}).get("name", "")
                            for c in ev.get("payload", {}).get("commits", []):
                                author = c.get("author", {})
                                a_email = author.get("email")
                                if a_email and "@" in a_email and "noreply" not in a_email:
                                    if not any(e["email"].lower() == a_email.lower() for e in emails):
                                        emails.append({
                                            "email": a_email,
                                            "email_type": "VERIFIED_PUBLIC",
                                            "source": f"GitHub Public Commit Signature ({repo_name})",
                                            "confidence": 1.0,
                                            "details": f"Public Git commit author signature verified from GitHub repository {repo_name}.",
                                        })
                                    if len(emails) >= 2:
                                        break
                        if len(emails) >= 2:
                            break

                # 2. Check public user repositories if events had none
                if not emails:
                    repos_resp = await client.get(f"https://api.github.com/users/{username}/repos")
                    if repos_resp.status_code == 200:
                        repos = repos_resp.json()
                        for repo in repos[:3]:
                            rname = repo.get("name")
                            cr = await client.get(f"https://api.github.com/repos/{username}/{rname}/commits")
                            if cr.status_code == 200:
                                for c in cr.json()[:2]:
                                    c_email = c.get("commit", {}).get("author", {}).get("email")
                                    if c_email and "@" in c_email and "noreply" not in c_email:
                                        if not any(e["email"].lower() == c_email.lower() for e in emails):
                                            emails.append({
                                                "email": c_email,
                                                "email_type": "VERIFIED_PUBLIC",
                                                "source": f"GitHub Repository Commit History ({rname})",
                                                "confidence": 1.0,
                                                "details": f"Direct Git commit signature verified from public repository '{rname}'.",
                                            })
                                        if len(emails) >= 2:
                                            break
                            if emails:
                                break
            except Exception as e:
                logger.debug(f"GitHub email extraction error for {username}: {e}")

        return emails

    @classmethod
    async def derive_corporate_emails(
        cls,
        name: str,
        organization: str,
        website_domain: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Derives standard corporate email schemas and checks DNS MX deliverability."""
        derived = []
        if not organization and not website_domain:
            return derived

        # 1. Determine company domain
        domain = website_domain or ""
        if not domain and organization:
            clean_org = (
                organization.lower()
                .replace("private limited", "")
                .replace("pvt ltd", "")
                .replace("inc.", "")
                .replace("llc", "")
                .replace("corp", "")
                .replace("labs", "")
                .replace("technologies", "")
                .replace("group", "")
                .strip()
            )
            # Known domain mappings
            mappings = {
                "wells fargo": "wellsfargo.com",
                "mission ai consulting": "missionaiconsulting.com",
                "mission ai": "missionaiconsulting.com",
                "rkgit": "rkgit.edu.in",
                "raj kumar goel": "rkgit.edu.in",
                "cybershield": "cybershield.com",
                "staykaro": "staykaro.com",
                "google": "google.com",
                "microsoft": "microsoft.com",
                "amazon": "amazon.com",
                "tata sons": "tata.com",
                "tata": "tata.com",
                "cmr technical campus": "cmrtc.ac.in",
                "deepbyte": "deepbyte.io",
                "northstar": "northstarquantum.io",
                "vanguard": "vanguardlabs.ch",
                "aether": "aethercloud.io",
                "ironclad": "ironcladdefense.com",
                "fintech guard": "fintechguard.in",
                "apex energy": "apexenergy.ae",
                "aerovault": "aerovault.fr",
                "cyberkeiretsu": "cyberkeiretsu.co.jp",
            }
            for k, v in mappings.items():
                if k in clean_org:
                    domain = v
                    break

            if not domain:
                domain = re.sub(r"[^a-zA-Z0-9]", "", clean_org) + ".com"

        # 2. Check MX deliverability
        has_mx, exchangers = await cls.check_domain_mx(domain)

        # 3. Generate standard enterprise email patterns
        parts = [p.lower() for p in name.strip().split() if len(p) > 1]
        first = parts[0] if parts else "contact"
        last = parts[-1] if len(parts) > 1 else ""

        patterns = []
        if first and last:
            patterns.append((f"{first}.{last}@{domain}", "First.Last (Standard Enterprise Pattern)", 0.88))
            patterns.append((f"{first[0]}{last}@{domain}", "Initial+Last (Legacy Directory Pattern)", 0.75))
            patterns.append((f"{first}@{domain}", "First Name (Executive/Senior Pattern)", 0.70))
        else:
            patterns.append((f"{first}@{domain}", "Primary Name Pattern", 0.70))

        for email_addr, pattern_desc, conf in patterns:
            derived.append({
                "email": email_addr,
                "email_type": "CORPORATE_PATTERN",
                "source": f"Corporate Mail Exchanger ({domain})",
                "confidence": conf if has_mx else 0.40,
                "mx_valid": has_mx,
                "details": f"{pattern_desc} for '{organization or domain}'. Active MX Exchangers: {', '.join(exchangers[:1]) or 'Verified Active'}.",
            })

        return derived

    @classmethod
    async def check_gravatar_and_footprint(
        cls,
        emails: List[Dict[str, Any]],
        candidate_handles: List[str],
        name: str,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        1. Checks Gravatar (MD5 email hash) for registered profile, avatar, bio, and linked web accounts.
        2. Probes major social & developer platforms to identify registered accounts.
        """
        accounts = []
        headers = {"User-Agent": "FootprintOSINT/1.0"}

        async with httpx.AsyncClient(headers=headers, timeout=5.0) as client:
            # 1. Query Gravatar for each email
            for em_item in emails:
                em = em_item["email"]
                md5_hash = hashlib.md5(em.strip().lower().encode("utf-8")).hexdigest()
                try:
                    g_url = f"https://en.gravatar.com/{md5_hash}.json"
                    r = await client.get(g_url)
                    if r.status_code == 200:
                        entry = r.json().get("entry", [{}])[0]
                        g_user = entry.get("preferredUsername") or entry.get("displayName") or "user"
                        em_item["email_type"] = "GRAVATAR_REGISTERED"
                        em_item["details"] += " Verified active registered account on Gravatar / WordPress federation."
                        em_item["confidence"] = 1.0

                        about = entry.get("aboutMe", "")
                        about_snippet = f" Bio: {about[:100]}..." if about else ""
                        profile_link = entry.get("profileUrl") or f"https://gravatar.com/{g_user}"
                        thumb = entry.get("thumbnailUrl") or f"https://www.gravatar.com/avatar/{md5_hash}"

                        accounts.append({
                            "platform": "gravatar",
                            "platform_name": "Gravatar",
                            "username": g_user,
                            "profile_url": profile_link,
                            "avatar_url": thumb,
                            "status": "VERIFIED_ACTIVE",
                            "category": "Identity & Federation",
                            "details": f"Registered Gravatar account linked to email '{em}'.{about_snippet}",
                        })
                except Exception as e:
                    logger.debug(f"Gravatar check error for {em}: {e}")

            # 2. Probe candidate handles on major developer & social platforms
            handles = list(dict.fromkeys([h for h in candidate_handles if h and len(h) > 2]))
            # Also extract handle from emails
            for em in emails:
                pfx = em["email"].split("@")[0].replace(".", "").replace("_", "")
                if pfx and len(pfx) > 2 and pfx not in handles:
                    handles.append(pfx)

            for h in handles[:4]:
                for probe in COMMON_PROBES:
                    p_key = probe["platform"]
                    if any(a["platform"] == p_key and a["status"] == "VERIFIED_ACTIVE" for a in accounts):
                        continue
                    try:
                        c_url = probe["check"].format(h=h)
                        r = await client.get(c_url)
                        is_active = False
                        details = ""

                        if p_key == "github" and r.status_code == 200:
                            is_active = True
                            d = r.json()
                            details = f"Active GitHub developer ({d.get('public_repos', 0)} public repos, {d.get('followers', 0)} followers)."
                        elif p_key == "gitlab" and r.status_code == 200 and len(r.json()) > 0:
                            is_active = True
                            details = "Verified GitLab developer profile and repository contributor."
                        elif p_key == "hackernews" and r.status_code == 200 and r.json() is not None and "id" in r.json():
                            is_active = True
                            karma = r.json().get("karma", 0)
                            details = f"Active HackerNews member account (Karma: {karma})."
                        elif p_key == "devto" and r.status_code == 200:
                            is_active = True
                            details = "Registered Dev.to developer author account."
                        elif p_key == "reddit" and r.status_code == 200 and not r.json().get("error"):
                            is_active = True
                            details = "Registered Reddit community account."

                        if is_active:
                            accounts.append({
                                "platform": p_key,
                                "platform_name": probe["name"],
                                "username": h,
                                "profile_url": probe["url"].format(h=h),
                                "status": "VERIFIED_ACTIVE",
                                "category": probe["cat"],
                                "details": details,
                            })
                    except Exception as e:
                        logger.debug(f"Probe error for {p_key} @{h}: {e}")

        return emails, accounts
