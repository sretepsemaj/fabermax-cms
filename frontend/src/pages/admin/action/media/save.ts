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

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const fileKey = String(form.get('file_key') || form.get('file_base') || '').trim();
	if (!fileKey) return redirect('/admin/media/images', 303);

	const replacement = form.get('file');
	const mediaRole = readTrimmed(form, 'media_role') ?? 'media_image';

	await saveAdminImageMedia(
		fileKey,
		{
			media_type: 'image',
			media_role: mediaRole,
			status: form.has('is_published') ? 'published' : 'draft',
			is_featured: form.has('is_featured'),
			title: readTrimmed(form, 'title'),
			description: readTrimmed(form, 'description'),
			price: readTrimmed(form, 'price'),
			detail_display_preset: mediaRole === 'media_image' ? (readTrimmed(form, 'detail_display_preset') ?? 'square') : undefined,
			collection: readTrimmed(form, 'collection') ?? readTrimmed(form, 'section'),
			category: readTrimmed(form, 'category'),
			tags: readTrimmed(form, 'tags'),
			materials: readTrimmed(form, 'materials'),
			replace_file: replacement instanceof File && replacement.size > 0 ? replacement : undefined,
		},
		{
			apiBaseUrl: resolveSsrApiBaseUrl(url.origin),
			headers: { cookie: request.headers.get('cookie') ?? '' },
		},
	);

	return redirect(`/admin/media/images/edit?file_key=${encodeURIComponent(fileKey)}`, 303);
};
