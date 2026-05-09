import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl, unwrapApiResponse } from '../../../../lib/api';
import { parseSiteSettingsForm } from '../../../../features/site/admin/forms/siteSettingsForm';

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
	const payload = parseSiteSettingsForm(form);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, '/admin/v1/site');

	const response = await fetch(upstreamUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie: request.headers.get('cookie') ?? '',
		},
		body: JSON.stringify(payload),
		credentials: 'include',
	});

	if (!response.ok) {
		let message = 'Site settings could not be saved right now. Please try again.';
		try {
			const data = unwrapApiResponse(await response.json(), response.status);
			if (typeof data === 'string' && data.trim()) message = data.trim();
		} catch (error) {
			if (error instanceof Error && error.message.trim()) message = error.message.trim();
		}
		const qs = new URLSearchParams({ error: message });
		return redirect(`/admin/site?${qs.toString()}`, 303);
	}

	await response.json().then((body) => unwrapApiResponse<unknown>(body, response.status)).catch(() => undefined);

	return redirect('/admin/site', 303);
};
