import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { deleteAdminImageAsset } from '../../../../features/assets/images/admin/api';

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
	const fileKey = String(form.get('file_key') || form.get('file_base') || '').trim();
	if (!fileKey) return redirect('/admin/assets/images', 303);

	await deleteAdminImageAsset(fileKey, {
		apiBaseUrl: resolveSsrApiBaseUrl(url.origin),
		headers: { cookie: request.headers.get('cookie') ?? '' },
	});

	return redirect('/admin/assets/images', 303);
};
