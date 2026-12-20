from pydantic import BaseModel
from datetime import datetime


class IssueLabel(BaseModel):
    name: str
    color: str | None = None


class IssueUser(BaseModel):
    login: str
    avatar_url: str | None = None
    html_url: str | None = None


class Issue(BaseModel):
    """Shape returned by GitHub Search API, re-exported by our /issues endpoint."""
    id: int
    number: int
    title: str
    html_url: str
    repository_url: str
    labels: list[IssueLabel] = []
    user: IssueUser | None = None
    comments: int = 0
    created_at: datetime
    updated_at: datetime
    body: str | None = None


class IssuesResponse(BaseModel):
    total_count: int
    items: list[Issue]
    cached: bool = False
