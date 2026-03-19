import { byId, createEl } from './lib/dom.js';
import { fetchJson } from './lib/http.js';
import { humanizeCategory } from './lib/strings.js';

function isPublished(item) {
	if (item && typeof item.isPublished === 'boolean') return item.isPublished;
	return true;
}

async function load() {
	const grid = byId('grid');
	const empty = byId('empty');
	if (!grid || !empty) return;

	grid.innerHTML = '';
	empty.style.display = 'none';

	let items;
	try {
		const { res, data } = await fetchJson('/api/images', { method: 'GET' });
		if (!res.ok) throw new Error(`Request failed: ${res.status}`);
		items = data;
	} catch {
		empty.textContent = 'Failed to load gallery.';
		empty.style.display = 'block';
		return;
	}

	if (!Array.isArray(items)) items = [];

	items = items.filter((it) => {
		const cat = String(it?.category || '')
			.trim()
			.toLowerCase();
		if (cat === 'portrait') return false;
		if (cat === 'story') return false;
		return isPublished(it);
	});

	if (items.length === 0) {
		empty.style.display = 'block';
		return;
	}

	for (const item of items) {
		const slug = item?.slug ? String(item.slug) : '';
		const file = item?.file ? String(item.file) : '';
		const canonicalPath = item?.canonicalPath ? String(item.canonicalPath) : '';
		const section = item?.section ? String(item.section) : '';
		const categorySlug = item?.category ? String(item.category) : '';
		const href = canonicalPath
			? canonicalPath
			: slug && section && categorySlug
				? `/${encodeURIComponent(section)}/${encodeURIComponent(categorySlug)}/${encodeURIComponent(slug)}`
				: '#';
		const a = createEl('a', {
			href,
			class: 'block rounded border overflow-hidden bg-white hover:border-gray-400',
		});
		const img = createEl('img', {
			src: item.thumb || '',
			alt: item.title || item.file || '',
			loading: 'lazy',
			class: 'w-full aspect-square object-cover bg-gray-100',
		});
		const body = createEl('div', { class: 'p-3' });
		const titleText = item.title || item.file || '';
		const descText = item.description || '';
		const priceText = item.price || '';
		const categoryText = item.category || '';
		const tagsText = Array.isArray(item.tags) ? item.tags.filter(Boolean).join(', ') : '';

		const title = createEl('div', { class: 'text-sm font-medium truncate', title: titleText }, [titleText]);
		const price = createEl('div', { class: 'mt-1 text-sm font-medium truncate', title: priceText }, [priceText]);
		const categoryEl = createEl('div', { class: 'mt-1 text-xs text-gray-600 truncate', title: categoryText }, [humanizeCategory(categoryText) || categoryText]);
		const tags = createEl('div', { class: 'mt-1 text-xs text-gray-600 truncate', title: tagsText }, [tagsText]);

		body.append(title, price, categoryEl, tags);
		a.append(img, body);
		grid.append(a);
	}
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', load);
} else {
	load();
}
