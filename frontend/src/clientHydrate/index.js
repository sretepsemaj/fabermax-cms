import { byId } from './lib/dom.js';
import { setStatus } from './lib/status.js';
import { fetchJson } from './lib/http.js';

function withBuster(url, buster) {
	const u = String(url || '');
	if (!u) return '';
	const b = String(buster || '').trim();
	if (!b) return u;
	const sep = u.includes('?') ? '&' : '?';
	return `${u}${sep}v=${encodeURIComponent(b)}`;
}

async function load() {
	const rows = Array.from(document.querySelectorAll('.featuredRow'));
	const statuses = Array.from(document.querySelectorAll('.featuredStatus'));
	if (!rows.length) return;

	for (const r of rows) r.innerHTML = '';
	for (const s of statuses) setStatus(s, 'Loading...');

	let items;
	try {
		const { res, data } = await fetchJson('/api/images/featured?limit=12', { method: 'GET' });
		if (!res.ok) throw new Error(`Request failed: ${res.status}`);
		items = data;
	} catch {
		for (const s of statuses) setStatus(s, '');
		return;
	}

	if (!Array.isArray(items) || !items.length) {
		for (const s of statuses) setStatus(s, '');
		return;
	}

	for (const item of items) {
		const file = item?.file ? String(item.file) : '';
		const slug = item?.slug ? String(item.slug) : '';
		const canonicalPath = item?.canonicalPath ? String(item.canonicalPath) : '';
		const section = item?.section ? String(item.section) : '';
		const category = item?.category ? String(item.category) : '';
		const buster = typeof item?.updatedAt === 'string' ? item.updatedAt.trim() : '';
		const src = item?.thumb || item?.webp || '';
		if (!src) continue;

		const a = document.createElement('a');
		a.href = canonicalPath
			? canonicalPath
			: slug && section && category
				? `/${encodeURIComponent(section)}/${encodeURIComponent(category)}/${encodeURIComponent(slug)}`
				: '/';
		a.className = 'block shrink-0';

		const img = document.createElement('img');
		img.src = withBuster(src, buster);
		img.alt = item?.title || file || 'Featured item';
		img.loading = 'lazy';
		img.className = 'h-64 w-64 rounded border bg-gray-100 object-cover';

		a.appendChild(img);
		for (const r of rows) r.appendChild(a.cloneNode(true));
	}

	for (const s of statuses) setStatus(s, '');
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', load);
} else {
	load();
}
