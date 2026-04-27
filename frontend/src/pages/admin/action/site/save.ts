import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import type { SiteSettings } from '../../../../features/site/core/types';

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

type ParseThemeResult =
	| { ok: true; value: Record<string, unknown> | null }
	| { ok: false; error: 'invalid-theme-json' | 'theme-must-be-object' };

function parseTheme(raw: string): ParseThemeResult {
	const value = raw.trim();
	if (!value) return { ok: true, value: null };

	try {
		const parsed = JSON.parse(value) as unknown;
		if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
			return { ok: false, error: 'theme-must-be-object' };
		}
		return { ok: true, value: parsed as Record<string, unknown> };
	} catch {
		return { ok: false, error: 'invalid-theme-json' };
	}
}

function readOptionalString(form: FormData, name: string): string | null {
	const value = String(form.get(name) || '').trim();
	return value ? value : null;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();

	const themeResult = parseTheme(String(form.get('theme') || ''));
	if (!themeResult.ok) {
		const qs = new URLSearchParams({ error: themeResult.error });
		return redirect(`/admin/site?${qs.toString()}`, 303);
	}

	const payload = {
		site_name: String(form.get('site_name') || '').trim() || 'My Site',
		site_name_font: readOptionalString(form, 'site_name_font'),
		logo_path: readOptionalString(form, 'logo_path'),
		primary_font: readOptionalString(form, 'primary_font'),
		theme: themeResult.value as SiteSettings['theme'],
		default_seo_title: readOptionalString(form, 'default_seo_title'),
		default_seo_description: readOptionalString(form, 'default_seo_description'),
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
