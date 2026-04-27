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
	const fileBase = String(form.get('file_base') || '').trim();
	if (!fileBase) return redirect('/admin/photos', 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, `/admin/photos/${encodeURIComponent(fileBase)}/save`);

	await fetch(upstreamUrl, {
		method: 'POST',
		headers: {
			cookie: request.headers.get('cookie') ?? '',
		},
		body: form,
		credentials: 'include',
	});

	return redirect(`/admin/photosEdit?file_base=${encodeURIComponent(fileBase)}`, 303);
};
