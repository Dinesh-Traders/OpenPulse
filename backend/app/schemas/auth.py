from pydantic import BaseModel, EmailStr, field_validator


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class GitHubCallbackRequest(BaseModel):
    code: str
    redirect_uri: str | None = None


class GoogleCallbackRequest(BaseModel):
    code: str
    redirect_uri: str | None = None
