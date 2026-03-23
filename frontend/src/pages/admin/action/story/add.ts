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

function newStoryId(): string {
	try {
		return `story-${crypto.randomUUID()}`;
	} catch {
		return `story-${Date.now()}-${Math.random().toString(16).slice(2)}`;
	}
}

function seedStory(id: string): StoryItem {
	return {
		id,
		title: '',
		body: '',
		materialNote: '',
		imageFile: '',
	};
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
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

	const id = newStoryId();
	nextItems.push(seedStory(id));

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

	return redirect(`/admin/story?id=${encodeURIComponent(id)}`, 303);
};
