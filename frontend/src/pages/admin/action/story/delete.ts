import type { APIRoute } from 'astro';

import type { StoryResponse } from '../../../../lib/types';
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
	const storyId = String(form.get('storyId') || '').trim();
	if (!storyId) return redirect('/admin/story', 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	const getUrl = joinUrl(apiBaseUrl, '/admin/content/story');
	const resp = await fetch(getUrl, {
		method: 'GET',
		headers: { cookie },
		credentials: 'include',
	});
	if (!resp.ok) return redirect('/admin/story', 303);

	const items = (await resp.json()) as StoryResponse;
	const nextItems = Array.isArray(items) ? items.slice() : [];
	const idx = nextItems.findIndex((it) => String(it?.id || '').trim() === storyId);
	if (idx < 0) return redirect('/admin/story', 303);

	nextItems.splice(idx, 1);

	const saveUrl = joinUrl(apiBaseUrl, '/admin/content/story');
	await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie,
		},
		body: JSON.stringify(nextItems),
		credentials: 'include',
	});

	const nextId = String(nextItems[0]?.id || '').trim();
	if (nextId) return redirect(`/admin/story?id=${encodeURIComponent(nextId)}`, 303);
	return redirect('/admin/story', 303);
};
