from pydantic import BaseModel, field_validator
from datetime import datetime
from app.models.contribution import ContributionStatus


class ContributionCreate(BaseModel):
    issue_github_id: int
    issue_number: int
    repo_full_name: str
    issue_title: str
    issue_url: str
    issue_language: str | None = None

    @field_validator("repo_full_name")
    @classmethod
    def validate_repo_slug(cls, v: str) -> str:
        if "/" not in v:
            raise ValueError("repo_full_name must be in 'owner/repo' format")
        return v


class ContributionUpdate(BaseModel):
    status: ContributionStatus | None = None
    pr_url: str | None = None
    pr_number: int | None = None
    notes: str | None = None


class ContributionRead(BaseModel):
    id: int
    user_id: int
    issue_github_id: int
    issue_number: int
    repo_full_name: str
    issue_title: str
    issue_url: str
    issue_language: str | None
    pr_url: str | None
    pr_number: int | None
    status: ContributionStatus
    notes: str | None
    started_at: datetime | None
    pr_opened_at: datetime | None
    pr_merged_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
