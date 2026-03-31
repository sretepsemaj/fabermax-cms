import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';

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

function redirectWithMessage(message: string): string {
	return `/admin/pages?message=${encodeURIComponent(message)}`;
}

function redirectWithError(error: string): string {
	return `/admin/pages?error=${encodeURIComponent(error)}`;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const id = Number(String(form.get('existingId') || form.get('id') || '').trim());
	if (!Number.isFinite(id) || id <= 0) return redirect(redirectWithError('Select a page before deleting.'), 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const deleteUrl = joinUrl(apiBaseUrl, `/admin/pages/${encodeURIComponent(String(id))}`);

	const deleted = await fetch(deleteUrl, {
		method: 'DELETE',
		headers: {
			cookie: request.headers.get('cookie') ?? '',
		},
		credentials: 'include',
	});
	if (!deleted.ok) return redirect(redirectWithError('Could not delete that page right now.'), 303);

	return redirect(redirectWithMessage('Page deleted.'), 303);
};
