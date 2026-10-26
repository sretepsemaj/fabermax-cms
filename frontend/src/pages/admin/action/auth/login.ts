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

export const POST: APIRoute = async ({ request, url }) => {
	const form = await request.formData();
	const email = String(form.get('email') || '').trim();
	const password = String(form.get('password') || '').trim();

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, '/admin/v1/auth/login');

	const res = await fetch(upstreamUrl, {
		method: 'POST',
		headers: withForwardedRequestHeaders({
			'Content-Type': 'application/json',
			cookie: request.headers.get('cookie') ?? '',
		}),
		body: JSON.stringify({ email, password }),
		credentials: 'include',
	});

	if (!res.ok) {
		return new Response(null, {
			status: 303,
			headers: {
				Location: redirectWithErrorKey('/admin/auth', 'admin.auth.failed'),
			},
		});
	}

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
