import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { putAdminStyleGuide } from '../../../../features/siteConfig/admin/api';
import { pageErrorMessage } from '../../../../features/pages/admin/errors';

const BACK = '/admin/site';
// Back to the style guide card, after the notice (a #fragment must come last).
const toCard = (location: string) => `${location}#style-guide`;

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
	try {
		await putAdminStyleGuide(String(form.get('style_guide') ?? ''), {
			apiBaseUrl: resolveSsrApiBaseUrl(url.origin),
			headers: { cookie: request.headers.get('cookie') ?? '' },
		});
	} catch (error) {
		const message = pageErrorMessage(error);
		return redirect(toCard(message ? redirectWithErrorText(BACK, message) : redirectWithErrorKey(BACK, 'admin.site_config.style_guide.save_failed')), 303);
	}
	return redirect(toCard(redirectWithMessageKey(BACK, 'admin.site_config.style_guide.saved')), 303);
};
