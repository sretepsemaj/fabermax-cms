import type { APIRoute } from 'astro';

import type { AboutConfig, AboutPerson } from '../../../../lib/types';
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

function newPersonId(): string {
	try {
		// Node 18+ / modern runtimes
		return `person-${crypto.randomUUID()}`;
	} catch {
		return `person-${Date.now()}-${Math.random().toString(16).slice(2)}`;
	}
}

function seedPerson(id: string): AboutPerson {
	return {
		id,
		enabled: true,
		name: '',
		role: '',
		portraitImageFile: '',
		bio: '',
		sections: [{ enabled: false, title: 'My Process', body: '' }],
		links: [{ enabled: false, label: 'Press Kit', url: '' }],
	};
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	const getUrl = joinUrl(apiBaseUrl, '/admin/content/about');
	const resp = await fetch(getUrl, {
		method: 'GET',
		headers: { cookie },
		credentials: 'include',
	});
	if (!resp.ok) return redirect('/admin/about', 303);

	const model = (await resp.json()) as AboutConfig;
	if (!model || typeof model !== 'object') return redirect('/admin/about', 303);
	if (!Array.isArray(model.people)) model.people = [];

	const id = newPersonId();
	model.people.push(seedPerson(id));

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

	return redirect(`/admin/about?personId=${encodeURIComponent(id)}`, 303);
};
