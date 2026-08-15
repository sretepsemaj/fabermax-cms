from pydantic import BaseModel, Field


class AdminLoginRequest(BaseModel):
    username: str | None = None
    email: str | None = None
    password: str


class AdminUserResponse(BaseModel):
    id: int
    username: str
    email: str | None = Field(default=None, exclude=True)
    is_active: bool
    last_login_at: str | None = None


class AdminLoginResponse(BaseModel):
    user: AdminUserResponse


class AdminSignupRequest(BaseModel):
    email: str
    password: str
    invite_token: str


class AdminSignupResponse(BaseModel):
    user: AdminUserResponse


class AdminMeResponse(BaseModel):
    user: AdminUserResponse


class AdminLogoutResponse(BaseModel):
    logged_out: bool = True
