export type AdminMe = {
    id: number;
    username: string;
    is_active: boolean;
};

export type AdminLoginResponse = {
    ok: true;
    user: {
        id: number;
        username: string;
    };
};