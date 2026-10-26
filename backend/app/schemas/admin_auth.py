from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AdminLoginRequest(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    username: str | None = None
    email: str | None = None
    password: str


class AdminUserRead(BaseModel):
    id: int
    username: str
    email: str | None = None
    is_active: bool
    last_login_at: datetime | None = None


class AdminLoginResult(BaseModel):
    user: AdminUserRead


class AdminSignupRequest(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    email: str
    password: str
    invite_token: str


class AdminSignupResult(BaseModel):
    user: AdminUserRead


class AdminMeRead(BaseModel):
    user: AdminUserRead


class AdminLogoutResult(BaseModel):
    logged_out: bool = True
