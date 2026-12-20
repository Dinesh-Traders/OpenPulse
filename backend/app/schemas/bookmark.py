from pydantic import BaseModel, HttpUrl, field_validator
from datetime import datetime


class BookmarkCreate(BaseModel):
    issue_github_id: int
    issue_number: int
    repo_full_name: str          # "owner/repo"
    issue_title: str
    issue_url: str
    issue_labels: str | None = None   # JSON-serialised label list
    issue_language: str | None = None

    @field_validator("repo_full_name")
    @classmethod
    def validate_repo_slug(cls, v: str) -> str:
        if "/" not in v:
            raise ValueError("repo_full_name must be in 'owner/repo' format")
        return v


class BookmarkRead(BaseModel):
    id: int
    user_id: int
    issue_github_id: int
    issue_number: int
    repo_full_name: str
    issue_title: str
    issue_url: str
    issue_labels: str | None
    issue_language: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
