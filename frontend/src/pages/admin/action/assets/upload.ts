import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { uploadAdminImageAsset } from '../../../../features/assets/images/admin/api';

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
	const assetRole = readTrimmed(form, 'asset_role') ?? 'inventory_image';

	if (!(file instanceof File)) return redirect('/admin/assets/images', 303);

	await uploadAdminImageAsset(
		file,
		{
			asset_type: 'image',
			asset_role: assetRole,
			status: form.has('isPublished') ? 'published' : 'draft',
			is_featured: form.has('isFeatured'),
			title: readTrimmed(form, 'title'),
			description: readTrimmed(form, 'description'),
			price: readTrimmed(form, 'price'),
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

	return redirect(`/admin/assets/images?asset_role=${encodeURIComponent(assetRole)}`, 303);
};
