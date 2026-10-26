import type { APIRoute } from 'astro';

import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { normalizeApiBase, resolveApiBaseUrl, unwrapApiResponse, withForwardedRequestHeaders } from '../../../../lib/api';
import { parseSiteConfigForm } from '../../../../features/siteConfig/admin/forms/siteConfigForm';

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
	const payload = parseSiteConfigForm(form);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const upstreamUrl = joinUrl(apiBaseUrl, '/admin/v1/site-config');

	const response = await fetch(upstreamUrl, {
		method: 'PUT',
		headers: withForwardedRequestHeaders({
			'Content-Type': 'application/json',
			cookie: request.headers.get('cookie') ?? '',
		}),
		body: JSON.stringify(payload),
		credentials: 'include',
	});

	if (!response.ok) {
		let message = '';
		try {
			const data = unwrapApiResponse(await response.json(), response.status);
			if (typeof data === 'string' && data.trim()) message = data.trim();
		} catch (error) {
			if (error instanceof Error && error.message.trim()) message = error.message.trim();
		}
		return redirect(
			message
				? redirectWithErrorText('/admin/site', message)
				: redirectWithErrorKey('/admin/site', 'admin.site_config.actions.save_failed'),
			303,
		);
	}

	await response.json().then((body) => unwrapApiResponse<unknown>(body, response.status)).catch(() => undefined);

	return redirect(`${redirectWithMessageKey('/admin/site', 'admin.site_config.actions.saved')}&orion_site_config_saved=1`, 303);
};
