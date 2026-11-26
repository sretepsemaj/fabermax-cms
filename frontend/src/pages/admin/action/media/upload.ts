import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { uploadAdminImageMedia } from '../../../../features/media/images/admin/api';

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

function readMaterials(form: FormData): string | undefined {
	const materials = form
		.getAll('materials')
		.map((value) => String(value || '').trim())
		.filter(Boolean);

	return materials.length ? materials.join(', ') : undefined;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const file = form.get('file');
	const mediaRole = readTrimmed(form, 'media_role') ?? 'media_image';

	if (!(file instanceof File)) return redirect('/admin/media/images', 303);

	await uploadAdminImageMedia(
		file,
		{
			media_type: 'image',
			media_role: mediaRole,
			status: form.has('isPublished') ? 'published' : 'draft',
			is_featured: form.has('isFeatured'),
			title: readTrimmed(form, 'title'),
			description: readTrimmed(form, 'description'),
			alt_text: readTrimmed(form, 'alt_text'),
			price: readTrimmed(form, 'price'),
			size: form.has('size') ? String(form.get('size') ?? '') : undefined,
			detail_display_preset: mediaRole === 'media_image' ? (readTrimmed(form, 'detail_display_preset') ?? 'square') : undefined,
			collection: readTrimmed(form, 'collection') ?? readTrimmed(form, 'section'),
			category: readTrimmed(form, 'category'),
			tags: readTrimmed(form, 'tags'),
			materials: readMaterials(form),
		},
		{
			apiBaseUrl: resolveSsrApiBaseUrl(url.origin),
			headers: { cookie: request.headers.get('cookie') ?? '' },
		},
	);

	return redirect(`/admin/media/images?media_role=${encodeURIComponent(mediaRole)}`, 303);
};
