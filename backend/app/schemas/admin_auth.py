from pydantic import BaseModel, ConfigDict


class AdminLoginRequest(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    username: str | None = None
    email: str | None = None
    password: str


class AdminUserResponse(BaseModel):
    id: int
    username: str
    email: str | None = None
    is_active: bool
    last_login_at: str | None = None


class AdminLoginResponse(BaseModel):
    user: AdminUserResponse


class AdminSignupRequest(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    email: str
    password: str
    invite_token: str


class AdminSignupResponse(BaseModel):
    user: AdminUserResponse


class AdminMeResponse(BaseModel):
    user: AdminUserResponse


class AdminLogoutResponse(BaseModel):
    logged_out: bool = True
