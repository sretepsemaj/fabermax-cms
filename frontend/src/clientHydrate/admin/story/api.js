import { fetchJson } from '../../lib/http.js';

export async function getStory() {
	const { res, data } = await fetchJson('/api/admin/content/story', { method: 'GET' });
	if (!res.ok) {
		const err = new Error('Failed to load story');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

export async function saveStoryApi(items) {
	const { res, data } = await fetchJson('/api/admin/content/story', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(items),
	});
	if (!res.ok) {
		const err = new Error('Failed to save story');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

export async function uploadImage(fileObj) {
	const form = new FormData();
	form.append('file', fileObj);
	form.append('title', 'story');
	form.append('category', 'story');
	form.append('isPublished', 'true');
	form.append('isFeatured', 'false');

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

export async function replaceImage(existingKey, fileObj) {
	const form = new FormData();
	form.append('file', fileObj);

	const { res, data } = await fetchJson(`/api/admin/images/${encodeURIComponent(existingKey)}/replace`, {
		method: 'POST',
		body: form,
	});

	if (res.ok) return data;

	const err = new Error('Replace failed');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function deleteImage(key) {
	const { res, data } = await fetchJson(`/api/admin/images/${encodeURIComponent(key)}`, { method: 'DELETE' });
	if (!res.ok && res.status !== 404) {
		const err = new Error('Delete failed');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return true;
}
