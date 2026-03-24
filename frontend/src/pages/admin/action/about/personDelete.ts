import type { APIRoute } from 'astro';

import type { AboutConfig } from '../../../../lib/types';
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
	const cookie = request.headers.get('cookie') ?? '';

	// Clear portrait first so the backend deletes the portrait file before the person is removed.
	// (The backend clear endpoint requires the person to still exist in the About model.)
	const clearUrl = joinUrl(apiBaseUrl, '/admin/content/about/portrait/clear');
	const clearForm = new FormData();
	clearForm.append('personId', personId);
	await fetch(clearUrl, {
		method: 'POST',
		headers: { cookie },
		body: clearForm,
		credentials: 'include',
	});

	const getUrl = joinUrl(apiBaseUrl, '/admin/content/about');
	const resp = await fetch(getUrl, {
		method: 'GET',
		headers: { cookie },
		credentials: 'include',
	});
	if (!resp.ok) return redirect('/admin/about', 303);

	const model = (await resp.json()) as AboutConfig;
	if (!model || typeof model !== 'object' || !Array.isArray(model.people)) {
		return redirect('/admin/about', 303);
	}

	const idx = model.people.findIndex((p) => String(p?.id || '').trim() === personId);
	if (idx < 0) return redirect('/admin/about', 303);

	model.people.splice(idx, 1);

	const saveUrl = joinUrl(apiBaseUrl, '/admin/content/about');
	await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie,
		},
		body: JSON.stringify(model),
		credentials: 'include',
	});

	const nextId = String(model.people[0]?.id || '').trim();
	if (nextId) return redirect(`/admin/about?personId=${encodeURIComponent(nextId)}`, 303);
	return redirect('/admin/about', 303);
};
