import { fetchJson } from '../../lib/http.js';

export async function getImages() {
	const { res, data } = await fetchJson('/api/images', { method: 'GET' });

	if (res.ok) return data;

	const err = new Error('Failed to load images');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function uploadImage(payload) {
	const form = new FormData();
	form.append('file', payload.file);

	if (payload.section != null) form.append('section', payload.section);
	if (payload.title != null) form.append('title', payload.title);
	if (payload.description != null) form.append('description', payload.description);
	if (payload.price != null) form.append('price', payload.price);
	if (payload.category != null) form.append('category', payload.category);
	if (payload.tags != null) form.append('tags', payload.tags);
	if (payload.materials != null) form.append('materials', payload.materials);

	form.append('isPublished', payload.isPublished === false ? 'false' : 'true');
	form.append('isFeatured', payload.isFeatured ? 'true' : 'false');

	const { res, data } = await fetchJson('/api/admin/upload', {
		method: 'POST',
		body: form,
	});

	if (res.ok) return data;

	const err = new Error('Upload failed');
	err.status = res.status;
	err.detail = data;
	throw err;
}
