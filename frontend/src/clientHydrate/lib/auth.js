import { fetchJson } from './http.js';

export async function requireSession(redirectTo = '/admin/auth') {
	try {
		const { res } = await fetchJson('/api/admin/auth/me', { method: 'GET' });

		if (res.ok) return true;

		if (res.status === 401 || res.status === 403) {
			window.location.href = redirectTo;
			return false;
		}

		return true;
	} catch {
		window.location.href = redirectTo;
		return false;
	}
}

export function redirectIfUnauthorized(error, redirectTo = '/admin/auth') {
	if (
		error &&
		typeof error === 'object' &&
		'status' in error &&
		(error.status === 401 || error.status === 403)
	) {
		window.location.href = redirectTo;
		return true;
	}

	return false;
}