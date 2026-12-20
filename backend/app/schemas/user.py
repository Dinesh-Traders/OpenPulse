from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime


class UserPublic(BaseModel):
    id: int
    username: str
    display_name: str | None
    avatar_url: str | None
    bio: str | None
    github_username: str | None
    github_url: str | None
    is_verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserMe(UserPublic):
    """Extended profile returned to the authenticated user themselves."""
    email: str | None
    is_active: bool
    last_login_at: datetime | None


class UserUpdate(BaseModel):
    display_name: str | None = None
    bio: str | None = None

    @field_validator("display_name", "bio", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str | None) -> str | None:
        return v.strip() if isinstance(v, str) else v
