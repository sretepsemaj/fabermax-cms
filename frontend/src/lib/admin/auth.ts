import { apiFetch } from '../api';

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

export function redirectToAdminAuth(): void {
	window.location.href = '/admin/auth';
}

export async function getAdminMe(
	options: { apiBaseUrl?: string; headers?: HeadersInit } = {},
): Promise<AdminMe> {
	return await apiFetch<AdminMe>('/admin/auth/me', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'GET',
		headers: options.headers,
		parseAs: 'json',
	});
}

export async function adminLogin(
	payload: { username: string; password: string },
	options: { apiBaseUrl?: string } = {},
): Promise<AdminLoginResponse> {
	return await apiFetch<AdminLoginResponse>('/admin/auth/login', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload),
		parseAs: 'json',
	});
}

export async function adminLogout(options: { apiBaseUrl?: string } = {}): Promise<void> {
	await apiFetch('/admin/auth/logout', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		parseAs: 'json',
	});
}

export async function requireAdminSession(options: { apiBaseUrl?: string } = {}): Promise<boolean> {
	try {
		await getAdminMe({ apiBaseUrl: options.apiBaseUrl });
		return true;
	} catch (e) {
		const maybeStatus = e && typeof e === 'object' && 'status' in e ? (e as any).status : undefined;
		if (maybeStatus === 401 || maybeStatus === 403 || maybeStatus === undefined) {
			redirectToAdminAuth();
			return false;
		}
		throw e;
	}
}
