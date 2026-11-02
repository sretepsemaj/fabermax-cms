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


class AdminSiteRead(BaseModel):
    """A site the user may open, and where."""

    slug: str
    name: str
    # "owner", "editor" or "operator".
    role: str
    # The site's own address, such as wendy.cms.fabermax.com.
    address: str
    admin_url: str
    # True when the request came in on this site's own address.
    current: bool
    # "customer", "demo" or "said_no": see services/sites/stage.py.
    stage: str = "customer"


class AdminHandoffCreate(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    site_slug: str


class AdminHandoffData(BaseModel):
    # Open this address to arrive logged in on the site's own address.
    redirect_url: str


class AdminHandoffRedeem(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    code: str

