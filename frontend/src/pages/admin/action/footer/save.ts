import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { updateAdminFooterSettings } from '../../../../features/footer/admin/api';
import { parseFooterSettingsForm } from '../../../../features/footer/admin/forms/footerForm';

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
	const target = '/admin/footer';
	const form = await request.formData();

	try {
		const payload = parseFooterSettingsForm(form);

		const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
		await updateAdminFooterSettings(payload, {
			apiBaseUrl,
			headers: {
				cookie: request.headers.get('cookie') ?? '',
			},
		});

		return redirect(redirectWithMessageKey(target, 'admin.actions.footer.saved'), 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: '';
		return redirect(
			message
				? redirectWithErrorText(target, message)
				: redirectWithErrorKey(target, 'admin.actions.footer.save_failed'),
			303,
		);
	}
};
