import { fetchJson } from '../../lib/http.js';

export async function getContact() {
	return await fetchJson('/api/admin/content/contact', { method: 'GET' });
}

export async function saveContact(model) {
	return await fetchJson('/api/admin/content/contact', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(model),
	});
}
