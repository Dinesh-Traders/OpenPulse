"""
Auth service — create or fetch a User from an OAuth provider profile.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from app.core.security import create_access_token
from sqlalchemy.sql import func


async def get_or_create_github_user(db: AsyncSession, github_profile: dict) -> User:
    """
    Given a GitHub user profile dict (from /user endpoint),
    return the existing User or create one.
    """
    github_id = str(github_profile["id"])

    # Try by github_id first
    result = await db.execute(select(User).where(User.github_id == github_id))
    user = result.scalar_one_or_none()

    if user:
        # Refresh profile data on every login
        user.avatar_url = github_profile.get("avatar_url") or user.avatar_url
        user.display_name = github_profile.get("name") or user.display_name
        user.github_url = github_profile.get("html_url") or user.github_url
        user.last_login_at = func.now()
        await db.flush()
        return user

    # Try by email (user may have signed up with email before)
    email = github_profile.get("email")
    if email:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user:
            user.github_id = github_id
            user.github_username = github_profile.get("login")
            user.github_url = github_profile.get("html_url")
            user.avatar_url = github_profile.get("avatar_url") or user.avatar_url
            user.last_login_at = func.now()
            await db.flush()
            return user

    # Create new user
    username = await _unique_username(db, github_profile.get("login", "user"))
    user = User(
        github_id=github_id,
        github_username=github_profile.get("login"),
        github_url=github_profile.get("html_url"),
        username=username,
        display_name=github_profile.get("name") or github_profile.get("login"),
        avatar_url=github_profile.get("avatar_url"),
        email=email,
        bio=github_profile.get("bio"),
        is_verified=True,  # GitHub accounts are pre-verified
    )
    db.add(user)
    await db.flush()
    return user


async def _unique_username(db: AsyncSession, base: str) -> str:
    """Return `base` if available, otherwise `base_2`, `base_3`, etc."""
    candidate = base
    suffix = 1
    while True:
        result = await db.execute(select(User).where(User.username == candidate))
        if result.scalar_one_or_none() is None:
            return candidate
        suffix += 1
        candidate = f"{base}_{suffix}"


def issue_token(user: User) -> str:
    return create_access_token(subject=user.id)
