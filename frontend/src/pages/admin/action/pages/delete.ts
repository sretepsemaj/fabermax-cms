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

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const path = String(form.get('existingPath') || form.get('path') || '').trim();
	if (!path) return redirect('/admin/pages', 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const deleteUrl = joinUrl(apiBaseUrl, `/admin/content/pages?path=${encodeURIComponent(path)}`);

	await fetch(deleteUrl, {
		method: 'DELETE',
		headers: {
			cookie: request.headers.get('cookie') ?? '',
		},
		credentials: 'include',
	});

	return redirect('/admin/pages', 303);
};
