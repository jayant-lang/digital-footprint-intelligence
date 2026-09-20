from typing import Any, Dict, List, Optional
from app.adapters.base import BaseSourceAdapter

class GitHubAdapter(BaseSourceAdapter):
    source_id = "github"
    name = "GitHub Public API"

    async def discover_profiles(self, query_name: str, context: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Queries public GitHub users and repository data.
        Falls back to empty list if rate limited or user not found.
        """
        results = []
        username_hint = (context or {}).get("username") or query_name.replace(" ", "").lower()
        url = f"https://api.github.com/users/{username_hint}"

        data = await self.safe_fetch(url)
        if data and "login" in data:
            results.append({
                "platform": "github",
                "profile_url": data.get("html_url", f"https://github.com/{data['login']}"),
                "username": data.get("login"),
                "display_name": data.get("name") or data.get("login"),
                "public_bio": data.get("bio"),
                "avatar_url": data.get("avatar_url"),
                "raw_observation": {
                    "company": data.get("company"),
                    "blog": data.get("blog"),
                    "location": data.get("location"),
                    "public_repos": data.get("public_repos"),
                    "created_at": data.get("created_at"),
                },
            })
        return results
