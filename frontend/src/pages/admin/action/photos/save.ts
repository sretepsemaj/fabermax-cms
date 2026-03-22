import type { APIRoute } from 'astro';

function normalizeApiBase(apiBase: string): string {
	const trimmed = String(apiBase || '').trim();
	if (!trimmed) return '';
	if (trimmed.startsWith('/')) return trimmed;

	const base = trimmed.endsWith('/') ? trimmed : `${trimmed}/`;
	if (base.endsWith('/api/') || base.endsWith('/api')) return base;
	try {
		return new URL('api/', base).toString();
	} catch {
		return '';
	}
}

function joinUrl(base: string, path: string): string {
	const b = base.endsWith('/') ? base : `${base}/`;
	const p = path.startsWith('/') ? path.slice(1) : path;
	return `${b}${p}`;
}

function resolveSsrApiBaseUrl(origin: string): string {
	const fromRuntime =
		typeof process !== 'undefined' && process.env && (process.env.API_BASE_URL || process.env.API_PROXY_TARGET)
			? process.env.API_BASE_URL || process.env.API_PROXY_TARGET
			: undefined;

	if (typeof fromRuntime === 'string' && fromRuntime.trim()) {
		const normalized = normalizeApiBase(fromRuntime);
		if (normalized) return normalized;
	}

	const fromPublic = import.meta.env.PUBLIC_API_BASE_URL;
	if (typeof fromPublic === 'string' && fromPublic.trim()) {
		const normalized = normalizeApiBase(fromPublic);
		if (normalized) return normalized;
	}

	return `${origin.replace(/\/$/, '')}/api`;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const fileBase = String(form.get('file_base') || '').trim();
	if (!fileBase) return redirect('/admin/photos', 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, `/admin/images/${encodeURIComponent(fileBase)}/save`);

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
