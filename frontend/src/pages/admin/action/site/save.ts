import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';

type NavItemPayload = {
	key: string;
	enabled: boolean;
	label: string;
	href: string;
};

type SitePayload = {
	siteName: string;
	logoPath: string;
	navItems: NavItemPayload[];
};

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

function parseNavItems(form: FormData): NavItemPayload[] {
	const indices = new Set<number>();
	for (const [key] of form.entries()) {
		const m = /^navItems\.(\d+)\./.exec(key);
		if (m) indices.add(Number(m[1]));
	}

	const sorted = Array.from(indices).filter((n) => Number.isFinite(n)).sort((a, b) => a - b);
	return sorted.map((idx) => {
		const key = String(form.get(`navItems.${idx}.key`) || '').trim();
		const label = String(form.get(`navItems.${idx}.label`) || '').trim();
		const href = String(form.get(`navItems.${idx}.href`) || '').trim();
		const enabled = form.get(`navItems.${idx}.enabled`) === 'true';
		return { key, label, href, enabled };
	});
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();

	const payload: SitePayload = {
		siteName: String(form.get('siteName') || '').trim(),
		logoPath: String(form.get('logoPath') || '').trim(),
		navItems: parseNavItems(form),
	};

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, '/admin/content/site');

	await fetch(upstreamUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie: request.headers.get('cookie') ?? '',
		},
		body: JSON.stringify(payload),
		credentials: 'include',
	});

	return redirect('/admin/site', 303);
};
