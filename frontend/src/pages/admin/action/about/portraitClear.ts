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
	const personId = String(form.get('personId') || '').trim();
	if (!personId) return redirect('/admin/about', 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, '/admin/content/about/portrait/clear');

	const upstreamForm = new FormData();
	upstreamForm.append('personId', personId);

	await fetch(upstreamUrl, {
		method: 'POST',
		headers: {
			cookie: request.headers.get('cookie') ?? '',
		},
		body: upstreamForm,
		credentials: 'include',
	});

	return redirect(`/admin/about?personId=${encodeURIComponent(personId)}`, 303);
};
