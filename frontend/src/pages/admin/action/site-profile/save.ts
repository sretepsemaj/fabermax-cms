import type { APIRoute } from 'astro';

import { getAdminSiteProfile, updateAdminSiteProfile } from '../../../../features/siteProfile/admin/api';
import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

function redirectWithMessage(message: string): string {
	return `/admin?message=${encodeURIComponent(message)}`;
}

function redirectWithError(error: string): string {
	return `/admin?error=${encodeURIComponent(error)}`;
}

function csvList(value: FormDataEntryValue | null): string[] {
	const seen = new Set<string>();
	return String(value || '')
		.split(',')
		.map((item) => item.trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, ''))
		.filter(Boolean)
		.filter((item) => {
			if (seen.has(item)) return false;
			seen.add(item);
			return true;
		});
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const profileKey = String(form.get('profile_key') || '').trim();
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const headers = { cookie: request.headers.get('cookie') ?? '' };

	try {
		const current = await getAdminSiteProfile({ apiBaseUrl, headers });
		const next = {
			...current,
			profile_key: profileKey || current.profile_key,
			label: profileKey === 'artist_portfolio' ? 'Artist Portfolio' : current.label,
			asset_vocabulary: {
				...current.asset_vocabulary,
				roles: csvList(form.get('roles')),
				collections: csvList(form.get('collections')),
			},
		};

		await updateAdminSiteProfile(next, { apiBaseUrl, headers });
		return redirect(redirectWithMessage('Site profile saved.'), 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: 'Site profile could not be saved.';
		return redirect(redirectWithError(message), 303);
	}
};
