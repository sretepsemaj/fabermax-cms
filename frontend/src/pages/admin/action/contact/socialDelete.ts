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
	const form = await request.formData();
	const idxRaw = String(form.get('idx') || '').trim();
	const idx = Number(idxRaw);
	if (!Number.isFinite(idx)) return redirect('/admin/contact', 303);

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
	if (!model || typeof model !== 'object' || !Array.isArray(model.socialLinks)) {
		return redirect('/admin/contact', 303);
	}

	if (idx < 0 || idx >= model.socialLinks.length) return redirect('/admin/contact', 303);
	model.socialLinks.splice(idx, 1);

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
