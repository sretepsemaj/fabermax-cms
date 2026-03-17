function el(tag, attrs = {}, children = []) {
	const node = document.createElement(tag);
	for (const [k, v] of Object.entries(attrs)) {
		if (k === 'class') node.className = v;
		else node.setAttribute(k, v);
	}
	for (const child of children) node.append(child);
	return node;
}

function isPublished(item) {
	if (item && typeof item.isPublished === 'boolean') return item.isPublished;
	return true;
}

function humanizeCategory(value) {
	const raw = String(value || '').trim();
	if (!raw) return '';
	const words = raw
		.replace(/[-_]+/g, ' ')
		.split(/\s+/g)
		.filter(Boolean)
		.map((w) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase());
	return words.join(' ');
}

async function apiJson(path) {
	const res = await fetch(path, { headers: { Accept: 'application/json' } });
	if (!res.ok) throw new Error(`Request failed: ${res.status}`);
	return res.json();
}

async function load() {
	const grid = document.getElementById('grid');
	const empty = document.getElementById('empty');
	if (!grid || !empty) return;

	grid.innerHTML = '';
	empty.style.display = 'none';

	let items;
	try {
		items = await apiJson('/api/images');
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
		const a = el('a', {
			href,
			class: 'block rounded border overflow-hidden bg-white hover:border-gray-400',
		});
		const img = el('img', {
			src: item.thumb || '',
			alt: item.title || item.file || '',
			loading: 'lazy',
			class: 'w-full aspect-square object-cover bg-gray-100',
		});
		const body = el('div', { class: 'p-3' });
		const titleText = item.title || item.file || '';
		const descText = item.description || '';
		const priceText = item.price || '';
		const categoryText = item.category || '';
		const tagsText = Array.isArray(item.tags) ? item.tags.filter(Boolean).join(', ') : '';

		const title = el('div', { class: 'text-sm font-medium truncate', title: titleText }, [titleText]);
		const price = el('div', { class: 'mt-1 text-sm font-medium truncate', title: priceText }, [priceText]);
		const categoryEl = el('div', { class: 'mt-1 text-xs text-gray-600 truncate', title: categoryText }, [humanizeCategory(categoryText) || categoryText]);
		const tags = el('div', { class: 'mt-1 text-xs text-gray-600 truncate', title: tagsText }, [tagsText]);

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
