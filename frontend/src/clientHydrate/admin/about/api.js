import { fetchJson } from '../../lib/http.js';

export async function apiUpload(path, formData) {
	const { res, data } = await fetchJson(path, {
		method: 'POST',
		body: formData,
	});

	if (res.ok) return data;

	const err = new Error('Upload failed');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function loadAboutApi() {
	const { res, data } = await fetchJson('/api/admin/content/about', { method: 'GET' });
	if (res.ok) return data;

	const err = new Error('Request failed');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function saveAboutApi(model) {
	const { res, data } = await fetchJson('/api/admin/content/about', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(model),
	});

	if (res.ok) return data;

	const err = new Error('Request failed');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function replacePortrait(existingKey, fileObj) {
	const form = new FormData();
	form.append('file', fileObj);
	return await apiUpload(`/api/admin/images/${encodeURIComponent(existingKey)}/replace`, form);
}

export async function uploadPortrait(fileObj, title) {
	const form = new FormData();
	form.append('file', fileObj);
	if (title != null) form.append('title', title);
	form.append('category', 'portrait');
	form.append('isPublished', 'true');
	form.append('isFeatured', 'false');
	return await apiUpload('/api/admin/upload', form);
}

export async function deleteImage(fileBase) {
	const { res, data } = await fetchJson(`/api/admin/images/${encodeURIComponent(fileBase)}`, {
		method: 'DELETE',
	});
	if (!res.ok && res.status !== 404) {
		const err = new Error('Delete failed');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return true;
}
