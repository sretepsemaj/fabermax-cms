import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { updateAdminHeaderNavSettings } from '../../../../features/headerNav/admin/api';
import { parseHeaderNavSettingsForm } from '../../../../features/headerNav/admin/forms/headerNavForm';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

function redirectWithMessage(path: string, message: string): string {
	const separator = path.includes('?') ? '&' : '?';
	return `${path}${separator}message=${encodeURIComponent(message)}`;
}

function redirectWithError(path: string, error: string): string {
	const separator = path.includes('?') ? '&' : '?';
	return `${path}${separator}error=${encodeURIComponent(error)}`;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const target = '/admin/headerNav';
	const form = await request.formData();

	try {
		const payload = parseHeaderNavSettingsForm(form);

		const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
		await updateAdminHeaderNavSettings(payload, {
			apiBaseUrl,
			headers: {
				cookie: request.headers.get('cookie') ?? '',
			},
		});

		return redirect(redirectWithMessage(target, 'Nav theme saved.'), 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: 'Nav theme could not be saved right now. Please try again.';
		return redirect(redirectWithError(target, message), 303);
	}
};
