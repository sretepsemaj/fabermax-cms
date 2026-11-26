import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { saveAdminImageMedia } from '../../../../features/media/images/admin/api';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

function readTrimmed(form: FormData, name: string): string | undefined {
	const value = String(form.get(name) || '').trim();
	return value || undefined;
}

// A field the form shows is sent even when empty, so clearing it in the form
// clears it on save. Fields the form does not show are left unchanged.
function readShown(form: FormData, name: string): string | undefined {
	return form.has(name) ? String(form.get(name) ?? '').trim() : undefined;
}

function readNumber(form: FormData, name: string): number | undefined {
	const value = readShown(form, name);
	return value ? Number(value) : undefined;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const fileKey = String(form.get('file_key') || form.get('file_base') || '').trim();
	if (!fileKey) return redirect('/admin/media/images', 303);

	const replacement = form.get('file');
	const mediaRole = readTrimmed(form, 'media_role') ?? 'media_image';

	await saveAdminImageMedia(
		fileKey,
		{
			media_role: mediaRole,
			status: form.has('is_published') ? 'published' : 'draft',
			is_featured: form.has('is_featured'),
			title: readShown(form, 'title'),
			description: readShown(form, 'description'),
			alt_text: readShown(form, 'alt_text'),
			price: readShown(form, 'price'),
			size: form.has('size') ? String(form.get('size') ?? '') : undefined,
			sort_order: readNumber(form, 'sort_order'),
			detail_display_preset: readTrimmed(form, 'detail_display_preset'),
			collection: readShown(form, 'collection'),
			category: readShown(form, 'category'),
			tags: readShown(form, 'tags'),
			materials: readShown(form, 'materials'),
			replace_file: replacement instanceof File && replacement.size > 0 ? replacement : undefined,
		},
		{
			apiBaseUrl: resolveSsrApiBaseUrl(url.origin),
			headers: { cookie: request.headers.get('cookie') ?? '' },
		},
	);

	return redirect(`/admin/media/images/edit?file_key=${encodeURIComponent(fileKey)}`, 303);
};
