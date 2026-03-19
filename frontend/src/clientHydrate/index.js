import { byId } from './lib/dom.js';
import { setStatus } from './lib/status.js';
import { fetchJson } from './lib/http.js';

function isPublished(item) {
	if (item && typeof item.isPublished === 'boolean') return item.isPublished;
	return true;
}

function pickFeatured(items) {
	if (!Array.isArray(items)) return [];
	return items.filter((it) => {
		if (!(it && typeof it.isFeatured === 'boolean' ? it.isFeatured : false)) return false;
		const cat = String(it?.category || '')
			.trim()
			.toLowerCase();
		if (cat === 'portrait') return false;
		if (cat === 'story') return false;
		return isPublished(it);
	});
}

function withBuster(url, buster) {
	const u = String(url || '');
	if (!u) return '';
	const b = String(buster || '').trim();
	if (!b) return u;
	const sep = u.includes('?') ? '&' : '?';
	return `${u}${sep}v=${encodeURIComponent(b)}`;
}

async function load() {
	const row = byId('featuredRow');
	const status = byId('featuredStatus');
	if (!row) return;

	row.innerHTML = '';

	setStatus(status, 'Loading...');

	let items;
	try {
		const { res, data } = await fetchJson('/api/images', { method: 'GET' });
		if (!res.ok) throw new Error(`Request failed: ${res.status}`);
		items = data;
	} catch {
		setStatus(status, '');
		return;
	}

	const featured = pickFeatured(items);
	if (!featured.length) {
		setStatus(status, '');
		return;
	}

	const max = 12;
	for (const item of featured.slice(0, max)) {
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
		row.appendChild(a);
	}

	setStatus(status, '');
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', load);
} else {
	load();
}
