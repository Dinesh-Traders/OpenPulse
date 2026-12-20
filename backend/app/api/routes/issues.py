"""
Issues route — server-side GitHub fetch with token + caching.
  GET /api/issues
"""
from fastapi import APIRouter, Query, HTTPException, status
from app.schemas.issue import IssuesResponse
from app.services.github_service import search_issues, RateLimitError, GitHubAPIError

router = APIRouter()

VALID_SORTS  = {"created", "updated", "comments"}
VALID_ORDERS = {"asc", "desc"}


@router.get("", response_model=IssuesResponse)
async def list_issues(
    language:  str | None = Query(None,       description="Filter by programming language"),
    sort:      str        = Query("created",  description="Sort field: created | updated | comments"),
    order:     str        = Query("desc",     description="Sort direction: asc | desc"),
    per_page:  int        = Query(100,        ge=1, le=100, description="Results per page (max 100)"),
    label:     str        = Query("good first issue", description="GitHub label to search for"),
):
    if sort not in VALID_SORTS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"sort must be one of {VALID_SORTS}",
        )
    if order not in VALID_ORDERS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"order must be one of {VALID_ORDERS}",
        )

    try:
        data = await search_issues(
            label=label,
            language=language,
            sort=sort,
            order=order,
            per_page=per_page,
        )
    except RateLimitError as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
        )
    except GitHubAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        )

    return IssuesResponse(
        total_count=data.get("total_count", 0),
        items=data.get("items", []),
        cached=data.get("cached", False),
    )
