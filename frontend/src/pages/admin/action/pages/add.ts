import type { APIRoute } from 'astro';

import type { SitePage } from '../../../../lib/types';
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

function defaultNewPath(): string {
	return `/page-${Date.now()}`;
}

function seedPage(path: string): Partial<SitePage> & { path: string } {
	return {
		path,
		title: '',
		template: 'custom',
		body: '',
		sortOrder: 0,
		isPublished: true,
	};
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	const newPath = defaultNewPath();
	const saveUrl = joinUrl(apiBaseUrl, '/admin/content/pages');

	await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie,
		},
		body: JSON.stringify(seedPage(newPath)),
		credentials: 'include',
	});

	return redirect(`/admin/pages?path=${encodeURIComponent(newPath)}`, 303);
};
