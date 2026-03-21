import { fetchJson } from '../../lib/http.js';

export async function getImages() {
	const { res, data } = await fetchJson('/api/admin/images', { method: 'GET' });

	if (res.ok) return data;

	const err = new Error('Failed to load images');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function getImage(fileBase) {
	const { res, data } = await fetchJson(`/api/admin/images/${encodeURIComponent(fileBase)}`, {
		method: 'GET',
	});

	if (res.ok) return data;

	const err = new Error('Failed to load image');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function patchImage(fileBase, payload) {
	const { res, data } = await fetchJson(`/api/admin/images/${encodeURIComponent(fileBase)}`, {
		method: 'PATCH',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload),
	});

	if (res.ok) return data;

	const err = new Error('Failed to save');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function replaceImage(fileBase, fileObj) {
	const form = new FormData();
	form.append('file', fileObj);

	const { res, data } = await fetchJson(`/api/admin/images/${encodeURIComponent(fileBase)}/replace`, {
		method: 'POST',
		body: form,
	});

	if (res.ok) return data;

	const err = new Error('Replace failed');
	err.status = res.status;
	err.detail = data;
	throw err;
}

export async function deleteImage(fileBase) {
	const { res, data } = await fetchJson(`/api/admin/images/${encodeURIComponent(fileBase)}`, {
		method: 'DELETE',
	});

	if (res.ok) return true;

	const err = new Error('Delete failed');
	err.status = res.status;
	err.detail = data;
	throw err;
}
