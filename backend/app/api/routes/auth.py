"""
Auth routes
  POST /api/auth/github/callback  — exchange GitHub OAuth code → JWT
  GET  /api/auth/me               — return current user profile
  PATCH /api/auth/me              — update display_name / bio
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.auth import TokenResponse, GitHubCallbackRequest
from app.schemas.user import UserMe, UserUpdate
from app.services.github_service import exchange_code_for_token, get_github_user, GitHubAPIError
from app.services.auth_service import get_or_create_github_user, issue_token

router = APIRouter()


# ── GitHub OAuth ─────────────────────────────────────────────────────────────

@router.post("/github/callback", response_model=TokenResponse)
async def github_callback(
    body: GitHubCallbackRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Frontend sends the `code` from GitHub's OAuth redirect.
    We exchange it for a GitHub access token, fetch the user profile,
    upsert into the DB, and return our own JWT.
    """
    try:
        gh_access_token = await exchange_code_for_token(body.code)
        github_profile  = await get_github_user(gh_access_token)
    except GitHubAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        )

    user = await get_or_create_github_user(db, github_profile)
    return TokenResponse(access_token=issue_token(user))


# ── Current user ─────────────────────────────────────────────────────────────

@router.get("/me", response_model=UserMe)
async def get_me(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's full profile."""
    return current_user


@router.patch("/me", response_model=UserMe)
async def update_me(
    body: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update mutable profile fields (display_name, bio)."""
    if body.display_name is not None:
        current_user.display_name = body.display_name
    if body.bio is not None:
        current_user.bio = body.bio
    await db.flush()
    return current_user


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Permanently delete the authenticated user and all their data (GDPR)."""
    await db.delete(current_user)
    await db.flush()
