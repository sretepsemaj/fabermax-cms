export type AdminMe = {
    id: number;
    username: string;
    email?: string | null;
    is_active: boolean;
};

export type AdminLoginResponse = {
    user: AdminMe;
};

export type AdminSignupResponse = {
    user: AdminMe;
};

export type AdminLogoutResponse = {
    logged_out: boolean;
};
