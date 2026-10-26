import type { APIRoute } from 'astro';

import { redirectWithErrorKey } from '../../../../lib/admin/actionMessages';
import { locationAfterSignIn } from '../../../../lib/admin/sites';
import { normalizeApiBase, resolveApiBaseUrl, withForwardedRequestHeaders } from '../../../../lib/api';

function joinUrl(base: string, path: string): string {
	const b = base.endsWith('/') ? base : `${base}/`;
	const p = path.startsWith('/') ? path.slice(1) : path;
	return `${b}${p}`;
}

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

type ApiErrorEnvelope = {
	ok?: boolean;
	error?: {
		code?: string;
		message?: string;
	} | null;
};

function signupErrorKey(code: string): string {
	if (code === 'ADMIN_SIGNUP_INVALID_EMAIL') return 'admin.auth.signup_invalid_email';
	if (code === 'ADMIN_SIGNUP_WEAK_PASSWORD') return 'admin.auth.signup_weak_password';
	if (code === 'ADMIN_SIGNUP_INVITE_INVALID') return 'admin.auth.signup_invalid_invite';
	if (code === 'ADMIN_SIGNUP_ACCOUNT_EXISTS') return 'admin.auth.signup_account_exists';
	return 'admin.auth.signup_failed';
}

async function resolveSignupErrorKey(res: Response): Promise<string> {
	try {
		const body = (await res.json()) as ApiErrorEnvelope;
		return signupErrorKey(String(body?.error?.code || ''));
	} catch {
		return 'admin.auth.signup_failed';
	}
}

export const POST: APIRoute = async ({ request, url }) => {
	const form = await request.formData();
	const email = String(form.get('email') || '').trim();
	const password = String(form.get('password') || '').trim();
	const invite_token = String(form.get('invite_token') || '').trim();

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, '/admin/v1/auth/signup');

	const res = await fetch(upstreamUrl, {
		method: 'POST',
		headers: withForwardedRequestHeaders({
			'Content-Type': 'application/json',
			cookie: request.headers.get('cookie') ?? '',
		}),
		body: JSON.stringify({ email, password, invite_token }),
		credentials: 'include',
	});

	if (!res.ok) {
		const errorKey = await resolveSignupErrorKey(res);
		return new Response(null, {
			status: 303,
			headers: {
				Location: redirectWithErrorKey('/admin/signup', errorKey),
			},
		});
	}

	// Straight to the new account's site, like after login.
	const setCookie = res.headers.get('set-cookie');
	const headers: HeadersInit = {
		Location: await locationAfterSignIn(setCookie),
	};
	if (setCookie) headers['Set-Cookie'] = setCookie;

	return new Response(null, {
		status: 303,
		headers,
	});
};
