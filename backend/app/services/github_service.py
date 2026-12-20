"""
GitHub API service — server-side fetch with in-memory TTL cache.
Uses an authenticated token for 5,000 req/hr instead of 60.
"""
import httpx
from app.core.cache import cache_get, cache_set
from app.core.config import get_settings

settings = get_settings()

GITHUB_SEARCH_URL = "https://api.github.com/search/issues"
CACHE_TTL = 900  # 15 minutes


def _auth_headers() -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
    return headers


async def search_issues(
    *,
    label: str = "good first issue",
    language: str | None = None,
    sort: str = "created",
    order: str = "desc",
    per_page: int = 100,
) -> dict:
    """
    Fetch issues from GitHub Search API.
    Returns the raw JSON dict (total_count + items).
    Results are cached by cache key for CACHE_TTL seconds.
    """
    q = f'is:issue is:open label:"{label}"'
    if language:
        q += f" language:{language}"

    cache_key = f"issues:{q}:{sort}:{order}:{per_page}"
    cached = cache_get(cache_key)
    if cached is not None:
        cached["cached"] = True
        return cached

    params = {
        "q": q,
        "sort": sort,
        "order": order,
        "per_page": str(per_page),
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            GITHUB_SEARCH_URL,
            params=params,
            headers=_auth_headers(),
        )

    if resp.status_code == 403 or resp.status_code == 429:
        body = resp.json()
        msg = body.get("message", "")
        raise RateLimitError(msg or f"GitHub rate limit ({resp.status_code})")

    if not resp.is_success:
        raise GitHubAPIError(f"GitHub API error {resp.status_code}")

    data = resp.json()
    data["cached"] = False
    cache_set(cache_key, data, ttl_seconds=CACHE_TTL)
    return data


async def get_github_user(access_token: str) -> dict:
    """Fetch the authenticated GitHub user profile using their OAuth access token."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            "https://api.github.com/user",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {access_token}",
            },
        )
    if not resp.is_success:
        raise GitHubAPIError(f"Failed to fetch GitHub user: {resp.status_code}")
    return resp.json()


async def exchange_code_for_token(code: str) -> str:
    """Exchange a GitHub OAuth code for an access token."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.post(
            "https://github.com/login/oauth/access_token",
            json={
                "client_id": settings.GITHUB_CLIENT_ID,
                "client_secret": settings.GITHUB_CLIENT_SECRET,
                "code": code,
            },
            headers={"Accept": "application/json"},
        )
    if not resp.is_success:
        raise GitHubAPIError("OAuth token exchange failed")
    data = resp.json()
    if "error" in data:
        raise GitHubAPIError(data.get("error_description", data["error"]))
    return data["access_token"]


# ── Custom exceptions ────────────────────────────────────────────────────────

class GitHubAPIError(Exception):
    """GitHub API returned an unexpected error."""


class RateLimitError(GitHubAPIError):
    """GitHub rate limit reached."""
