import type { APIRoute } from 'astro';

import type { StoryItem, StoryResponse } from '../../../../lib/types';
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

function patchItem(item: StoryItem, form: FormData): StoryItem {
	return {
		...item,
		title: String(form.get('title') || '').trim(),
		body: String(form.get('body') || '').trim(),
		materialNote: String(form.get('materialNote') || '').trim(),
		imageFile: String(form.get('imageFile') || '').trim(),
	};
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
	if (!resp.ok) return redirect(`/admin/story?id=${encodeURIComponent(storyId)}`, 303);

	const items = (await resp.json()) as StoryResponse;
	const nextItems = Array.isArray(items) ? items.slice() : [];
	const idx = nextItems.findIndex((it) => String(it?.id || '').trim() === storyId);
	if (idx < 0) return redirect('/admin/story', 303);

	nextItems[idx] = patchItem(nextItems[idx], form);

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

	return redirect(`/admin/story?id=${encodeURIComponent(storyId)}`, 303);
};
