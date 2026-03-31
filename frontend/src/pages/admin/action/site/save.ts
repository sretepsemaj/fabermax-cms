import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import type { SiteSettings } from '../../../../lib/types';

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

function parseTheme(raw: string): SiteSettings['theme'] {
	const value = raw.trim();
	if (!value) return null;
	try {
		return JSON.parse(value) as SiteSettings['theme'];
	} catch {
		return null;
	}
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();

	const payload = {
		site_name: String(form.get('siteName') || '').trim(),
		logo_path: String(form.get('logoPath') || '').trim() || null,
		primary_font: String(form.get('primaryFont') || '').trim() || null,
		heading_font: String(form.get('headingFont') || '').trim() || null,
		theme: parseTheme(String(form.get('theme') || '')),
		default_seo_title: String(form.get('defaultSeoTitle') || '').trim() || null,
		default_seo_description: String(form.get('defaultSeoDescription') || '').trim() || null,
		footer_text: String(form.get('footerText') || '').trim() || null,
	};

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, '/admin/site');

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
