import type { APIRoute } from 'astro';

import { getAdminSiteProfile, updateAdminSiteProfile } from '../../../../features/siteProfile/admin/api';
import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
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
	const adminLocale = String(form.get('admin_locale') || '').trim().toLowerCase();
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const headers = { cookie: request.headers.get('cookie') ?? '' };

	try {
		const current = await getAdminSiteProfile({ apiBaseUrl, headers });
		const enabledLocales = current.localization.enabled_locales.length
			? current.localization.enabled_locales
			: ['en'];
		const nextAdminLocale = enabledLocales.includes(adminLocale)
			? adminLocale
			: current.localization.admin_locale;
		const next = {
			...current,
			profile_key: profileKey || current.profile_key,
			label: profileKey === 'general_website' || profileKey === 'artist_portfolio'
				? 'General Website'
				: current.label,
			localization: {
				...current.localization,
				admin_locale: nextAdminLocale,
			},
			media_vocabulary: {
				...current.media_vocabulary,
				collections: csvList(form.get('collections')),
			},
		};

		await updateAdminSiteProfile(next, { apiBaseUrl, headers });
		return redirect(redirectWithMessageKey('/admin', 'admin.actions.site_profile.saved'), 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: '';
		return redirect(
			message
				? redirectWithErrorText('/admin', message)
				: redirectWithErrorKey('/admin', 'admin.actions.site_profile.save_failed'),
			303,
		);
	}
};
