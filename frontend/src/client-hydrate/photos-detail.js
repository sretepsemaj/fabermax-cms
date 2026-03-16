function qs(id) {
	return document.getElementById(id);
}

function normalizeApiBase(apiBase) {
	const trimmed = String(apiBase || '')
		.trim()
		.replace(/=+$/, '');
	if (!trimmed) return '';
	if (trimmed.startsWith('/')) return trimmed;
	const base = trimmed.endsWith('/') ? trimmed : `${trimmed}/`;
	if (base.endsWith('/api/') || base.endsWith('/api')) return base;
	try {
		return new URL('api/', base).toString();
	} catch {
		return '';
	}
}

function toApiUrl(path) {
	const apiBase = (import.meta.env && import.meta.env.PUBLIC_API_BASE_URL) || '';
	if (typeof apiBase !== 'string' || !apiBase.trim()) {
		if (String(path || '').startsWith('/api/')) return path;
		const p = String(path || '');
		return `/api${p.startsWith('/') ? p : `/${p}`}`;
	}

	const normalized = normalizeApiBase(apiBase);
	if (!normalized) return path;

	try {
		if (normalized.startsWith('/')) {
			const p = String(path || '');
			return `${normalized.replace(/\/$/, '')}${p.startsWith('/') ? p : `/${p}`}`;
		}
		return new URL(path.replace(/^\//, ''), normalized).toString();
	} catch {
		return path;
	}
}

function isPublished(item) {
	if (item && typeof item.isPublished === 'boolean') return item.isPublished;
	return true;
}

async function apiJson(path) {
	const url = path.startsWith('http') ? path : toApiUrl(path);
	const res = await fetch(url, { headers: { Accept: 'application/json' } });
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

	let res;
	let data;
	try {
		({ res, data } = await apiJson(`/images/public/file/${encodeURIComponent(file)}`));
	} catch {
		status.textContent = 'Failed to load photo.';
		return;
	}

	if (!res || !res.ok || !data) {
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
