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

function parseBool(form: FormData, name: string, fallback: boolean): boolean {
	if (!form.has(name)) return fallback;
	return form.get(name) === 'true';
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();

	const existingPath = String(form.get('existingPath') || '').trim();
	const path = String(form.get('path') || '').trim();
	if (!path) return redirect('/admin/pages', 303);

	const payload: Partial<SitePage> & { path: string } = {
		path,
		title: String(form.get('title') || '').trim(),
		template: String(form.get('template') || 'custom').trim().toLowerCase(),
		body: String(form.get('body') || ''),
		sortOrder: Number(String(form.get('sortOrder') || '0')) || 0,
		isPublished: parseBool(form, 'isPublished', false),
	};

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	if (existingPath && existingPath !== path) {
		const deleteUrl = joinUrl(apiBaseUrl, `/admin/content/pages?path=${encodeURIComponent(existingPath)}`);
		await fetch(deleteUrl, {
			method: 'DELETE',
			headers: { cookie },
			credentials: 'include',
		});
	}

	const saveUrl = joinUrl(apiBaseUrl, '/admin/content/pages');
	await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie,
		},
		body: JSON.stringify(payload),
		credentials: 'include',
	});

	return redirect(`/admin/pages?path=${encodeURIComponent(path)}`, 303);
};
