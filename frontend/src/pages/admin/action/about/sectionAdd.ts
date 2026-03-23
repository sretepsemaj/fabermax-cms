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

	const getUrl = joinUrl(apiBaseUrl, '/admin/content/about');
	const resp = await fetch(getUrl, {
		method: 'GET',
		headers: { cookie },
		credentials: 'include',
	});
	if (!resp.ok) return redirect(`/admin/about?personId=${encodeURIComponent(personId)}`, 303);

	const model = (await resp.json()) as AboutConfig;
	const people = model && typeof model === 'object' && Array.isArray(model.people) ? model.people : [];
	const person = people.find((p) => String(p?.id || '').trim() === personId);
	if (!person) return redirect('/admin/about', 303);
	if (!Array.isArray(person.sections)) person.sections = [];

	person.sections.push({ enabled: false, title: '', body: '' });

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

	return redirect(`/admin/about?personId=${encodeURIComponent(personId)}`, 303);
};
