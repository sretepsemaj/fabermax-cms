from pydantic import BaseModel


class AdminLoginRequest(BaseModel):
    username: str
    password: str


class AdminUserResponse(BaseModel):
    id: int
    username: str
    is_active: bool
    last_login_at: str | None = None


class AdminLoginResponse(BaseModel):
    user: AdminUserResponse


class AdminMeResponse(BaseModel):
    user: AdminUserResponse


class AdminLogoutResponse(BaseModel):
    logged_out: bool = True
