"""
Bookmarks routes — save / list / delete a bookmarked issue.
  GET    /api/bookmarks
  POST   /api/bookmarks
  DELETE /api/bookmarks/{bookmark_id}
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.bookmark import Bookmark
from app.schemas.bookmark import BookmarkCreate, BookmarkRead

router = APIRouter()


@router.get("", response_model=list[BookmarkRead])
async def list_bookmarks(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all bookmarks for the authenticated user, newest first."""
    result = await db.execute(
        select(Bookmark)
        .where(Bookmark.user_id == current_user.id)
        .order_by(Bookmark.created_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=BookmarkRead, status_code=status.HTTP_201_CREATED)
async def create_bookmark(
    body: BookmarkCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Bookmark a GitHub issue. Returns 409 if already bookmarked."""
    bookmark = Bookmark(
        user_id=current_user.id,
        issue_github_id=body.issue_github_id,
        issue_number=body.issue_number,
        repo_full_name=body.repo_full_name,
        issue_title=body.issue_title,
        issue_url=body.issue_url,
        issue_labels=body.issue_labels,
        issue_language=body.issue_language,
    )
    db.add(bookmark)
    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Issue already bookmarked",
        )
    return bookmark


@router.delete("/{bookmark_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bookmark(
    bookmark_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a bookmark. Returns 404 if not found or not owned by user."""
    result = await db.execute(
        select(Bookmark).where(
            Bookmark.id == bookmark_id,
            Bookmark.user_id == current_user.id,
        )
    )
    bookmark = result.scalar_one_or_none()
    if not bookmark:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
    await db.delete(bookmark)
    await db.flush()
