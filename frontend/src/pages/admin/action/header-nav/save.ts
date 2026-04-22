import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { parseHeaderNavSettingsForm } from '../../../../features/headerNav/admin/forms/headerNavForm';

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

function redirectWithMessage(path: string, message: string): string {
	const separator = path.includes('?') ? '&' : '?';
	return `${path}${separator}message=${encodeURIComponent(message)}`;
}

function redirectWithError(path: string, error: string): string {
	const separator = path.includes('?') ? '&' : '?';
	return `${path}${separator}error=${encodeURIComponent(error)}`;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const target = '/admin/navigation';
	const form = await request.formData();

	try {
		const payload = parseHeaderNavSettingsForm(form);

		const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
		const upstreamUrl = joinUrl(apiBaseUrl, '/admin/header-nav');

		const response = await fetch(upstreamUrl, {
			method: 'PUT',
			headers: {
				'Content-Type': 'application/json',
				cookie: request.headers.get('cookie') ?? '',
			},
			body: JSON.stringify(payload),
			credentials: 'include',
		});

		if (!response.ok) {
			return redirect(redirectWithError(target, 'Nav theme could not be saved right now. Please try again.'), 303);
		}

		return redirect(redirectWithMessage(target, 'Nav theme saved.'), 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: 'Nav theme could not be saved right now. Please try again.';
		return redirect(redirectWithError(target, message), 303);
	}
};
