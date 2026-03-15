function qs(id) {
	return document.getElementById(id);
}

function isPublished(item) {
	if (item && typeof item.isPublished === 'boolean') return item.isPublished;
	return true;
}

async function apiJson(path) {
	const res = await fetch(path, { headers: { Accept: 'application/json' } });
	let data = null;
	try {
		data = await res.json();
	} catch {
		data = null;
	}
	return { res, data };
}

function getFileParam() {
	try {
		const url = new URL(window.location.href);
		return (url.searchParams.get('file') || '').trim();
	} catch {
		return '';
	}
}

function setText(el, value) {
	if (!el) return;
	el.textContent = String(value || '');
}

function formatMaterials(item) {
	if (Array.isArray(item?.materials)) {
		return item.materials.filter(Boolean).join(', ');
	}
	return '';
}

function getCacheBuster(item) {
	if (item && typeof item.updatedAt === 'string' && item.updatedAt.trim()) return item.updatedAt.trim();
	try {
		const b = sessionStorage.getItem('adminPhotosBuster');
		return b ? String(b) : '';
	} catch {
		return '';
	}
}

function withBuster(url, buster) {
	const u = String(url || '');
	if (!u) return '';
	if (!buster) return u;
	const sep = u.includes('?') ? '&' : '?';
	return `${u}${sep}v=${encodeURIComponent(String(buster))}`;
}

async function load() {
	const status = qs('status');
	const content = qs('content');
	const img = qs('image');
	const title = qs('title');
	const desc = qs('description');
	const price = qs('price');
	const materials = qs('materials');

	if (!status || !content || !img || !title || !desc || !price || !materials) return;

	content.style.display = 'none';
	status.textContent = 'Loading...';

	const file = getFileParam();
	if (!file) {
		status.textContent = 'Missing photo id.';
		return;
	}

	const { res, data } = await apiJson(`/api/images/public/file/${encodeURIComponent(file)}`);
	if (!res.ok || !data) {
		status.textContent = 'Photo not found.';
		return;
	}

	try {
		const slug = data?.slug ? String(data.slug) : '';
		if (slug) {
			window.history.replaceState({}, '', `/photos/${encodeURIComponent(slug)}`);
		}
	} catch {
		// ignore
	}

	const cat = String(data?.category || '').trim().toLowerCase();
	if (cat === 'portrait' || cat === 'story' || !isPublished(data)) {
		status.textContent = 'Photo not found.';
		return;
	}

	const buster = getCacheBuster(data);
	img.src = withBuster(data.webp || '', buster);
	img.alt = data.title || data.file || '';

	setText(title, data.title || data.file || '');
	setText(desc, data.description || '');
	setText(price, data.price || '');
	setText(materials, formatMaterials(data));

	status.textContent = '';
	content.style.display = '';
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', load);
} else {
	load();
}
