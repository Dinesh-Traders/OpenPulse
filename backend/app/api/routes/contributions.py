"""
Contributions routes — track progress on a GitHub issue.
  GET    /api/contributions
  POST   /api/contributions
  PATCH  /api/contributions/{contribution_id}
  DELETE /api/contributions/{contribution_id}
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.sql import func

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.contribution import Contribution, ContributionStatus
from app.schemas.contribution import ContributionCreate, ContributionUpdate, ContributionRead

router = APIRouter()

# Status transitions that set a timestamp
_TIMESTAMP_MAP = {
    ContributionStatus.in_progress: "started_at",
    ContributionStatus.pr_opened:   "pr_opened_at",
    ContributionStatus.pr_merged:   "pr_merged_at",
}


@router.get("", response_model=list[ContributionRead])
async def list_contributions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all contribution records for the authenticated user."""
    result = await db.execute(
        select(Contribution)
        .where(Contribution.user_id == current_user.id)
        .order_by(Contribution.updated_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=ContributionRead, status_code=status.HTTP_201_CREATED)
async def create_contribution(
    body: ContributionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Start tracking an issue (initial status: bookmarked)."""
    # Check for duplicate
    result = await db.execute(
        select(Contribution).where(
            Contribution.user_id == current_user.id,
            Contribution.issue_github_id == body.issue_github_id,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already tracking this issue",
        )

    contribution = Contribution(
        user_id=current_user.id,
        issue_github_id=body.issue_github_id,
        issue_number=body.issue_number,
        repo_full_name=body.repo_full_name,
        issue_title=body.issue_title,
        issue_url=body.issue_url,
        issue_language=body.issue_language,
        status=ContributionStatus.bookmarked,
    )
    db.add(contribution)
    await db.flush()
    return contribution


@router.patch("/{contribution_id}", response_model=ContributionRead)
async def update_contribution(
    contribution_id: int,
    body: ContributionUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update status, PR URL/number, or notes for a tracked issue."""
    result = await db.execute(
        select(Contribution).where(
            Contribution.id == contribution_id,
            Contribution.user_id == current_user.id,
        )
    )
    contribution = result.scalar_one_or_none()
    if not contribution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contribution not found")

    if body.status is not None:
        contribution.status = body.status
        # Stamp the relevant timestamp on first transition
        ts_field = _TIMESTAMP_MAP.get(body.status)
        if ts_field and getattr(contribution, ts_field) is None:
            setattr(contribution, ts_field, func.now())

    if body.pr_url is not None:
        contribution.pr_url = body.pr_url
    if body.pr_number is not None:
        contribution.pr_number = body.pr_number
    if body.notes is not None:
        contribution.notes = body.notes

    await db.flush()
    return contribution


@router.delete("/{contribution_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contribution(
    contribution_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a contribution record."""
    result = await db.execute(
        select(Contribution).where(
            Contribution.id == contribution_id,
            Contribution.user_id == current_user.id,
        )
    )
    contribution = result.scalar_one_or_none()
    if not contribution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contribution not found")
    await db.delete(contribution)
    await db.flush()
