import type { APIRoute } from 'astro';

import type { ContactConfig } from '../../../../lib/types';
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
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	const getUrl = joinUrl(apiBaseUrl, '/admin/content/contact');
	const resp = await fetch(getUrl, {
		method: 'GET',
		headers: { cookie },
		credentials: 'include',
	});
	if (!resp.ok) return redirect('/admin/contact', 303);

	const model = (await resp.json()) as ContactConfig;
	if (!model || typeof model !== 'object') return redirect('/admin/contact', 303);
	if (!Array.isArray(model.socialLinks)) model.socialLinks = [];

	model.socialLinks.push({ enabled: true, platform: 'custom', label: '', url: '' });

	const saveUrl = joinUrl(apiBaseUrl, '/admin/content/contact');
	await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie,
		},
		body: JSON.stringify(model),
		credentials: 'include',
	});

	return redirect('/admin/contact', 303);
};
