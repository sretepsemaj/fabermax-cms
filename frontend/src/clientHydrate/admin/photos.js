async function apiJson(path, options = {}) {
	const res = await fetch(path, {
		...options,
		credentials: 'include',
		headers: {
			Accept: 'application/json',
			...(options.headers || {}),
		},
	});
	let data = null;
	try {
		data = await res.json();
	} catch {
		data = null;
	}
	return { res, data };
}

async function requireSession() {
	try {
		const { res } = await apiJson('/api/admin/auth/me', { method: 'GET' });
		if (res.ok) return true;
		if (res.status === 401 || res.status === 403) {
			window.location.href = '/admin/auth';
			return false;
		}
		return true;
	} catch {
		window.location.href = '/admin/auth';
		return false;
	}
}

function el(tag, attrs = {}, children = []) {
	const node = document.createElement(tag);
	for (const [k, v] of Object.entries(attrs)) {
		if (k === 'class') node.className = v;
		else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
		else if (v === null || v === undefined || v === false) continue;
		else node.setAttribute(k, v);
	}
	for (const child of children) node.append(child);
	return node;
}

function isPublished(item) {
	if (item && typeof item.isPublished === 'boolean') return item.isPublished;
	return true;
}

function normalizeText(value) {
	return String(value || '').toLowerCase();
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

function itemMatchesSearch(item, term) {
	if (!term) return true;
	const t = normalizeText(term);
	const parts = [
		item?.title,
		item?.description,
		item?.category,
		item?.file,
		Array.isArray(item?.tags) ? item.tags.join(' ') : '',
		Array.isArray(item?.materials) ? item.materials.join(' ') : '',
	].map(normalizeText);
	return parts.some((p) => p.includes(t));
}

function parsePrice(value) {
	const s = String(value || '')
		.replace(/\$/g, '')
		.replace(/[^0-9.]+/g, '')
		.trim();
	if (!s) return null;
	const n = Number(s);
	return Number.isFinite(n) ? n : null;
}

async function getImages() {
	const { res, data } = await apiJson('/api/images', { method: 'GET' });
	if (!res.ok) {
		const err = new Error('Failed to load images');
		err.status = res.status;
		err.data = data;
		throw err;
	}
	return data;
}

async function uploadImage(payload) {
	const form = new FormData();
	form.append('file', payload.file);
	if (payload.section != null) form.append('section', payload.section);
	if (payload.title != null) form.append('title', payload.title);
	if (payload.description != null) form.append('description', payload.description);
	if (payload.price != null) form.append('price', payload.price);
	if (payload.category != null) form.append('category', payload.category);
	if (payload.tags != null) form.append('tags', payload.tags);
	if (payload.materials != null) form.append('materials', payload.materials);
	form.append('isPublished', payload.isPublished === false ? 'false' : 'true');
	form.append('isFeatured', payload.isFeatured ? 'true' : 'false');

	const res = await fetch('/api/upload', {
		method: 'POST',
		body: form,
		credentials: 'include',
		headers: { Accept: 'application/json' },
	});

	let data = null;
	try {
		data = await res.json();
	} catch {
		data = null;
	}

	if (!res.ok) {
		const err = new Error('Upload failed');
		err.status = res.status;
		err.detail = data;
		throw err;
	}

	return data;
}

function init() {
	const list = document.getElementById('list');
	const uploadForm = document.getElementById('uploadForm');
	const uploadStatus = document.getElementById('uploadStatus');
	const uploadIsPublished = document.getElementById('isPublished');
	const uploadIsFeatured = document.getElementById('isFeatured');
	const uploadSection = document.getElementById('section');
	const uploadCategory = document.getElementById('category');
	const uploadTitle = document.getElementById('title');
	const uploadMaterials = document.getElementById('materials');
	const uploadMaterials1 = document.getElementById('materials1');
	const uploadMaterials2 = document.getElementById('materials2');
	const uploadMaterials3 = document.getElementById('materials3');
	const urlPreview = document.getElementById('urlPreview');
	const categoryUploadList = document.getElementById('categoryUploadList');
	const materialsUploadList = document.getElementById('materialsUploadList');
	const searchInput = document.getElementById('searchInput');
	const searchBtn = document.getElementById('searchBtn');
	const clearBtn = document.getElementById('clearBtn');
	const publishedFilter = document.getElementById('publishedFilter');
	const categoryFilter = document.getElementById('categoryFilter');
	const sortSelect = document.getElementById('sortSelect');
	const statusLine = document.getElementById('statusLine');
	const pager = document.getElementById('pager');

	if (!list || !uploadForm || !uploadStatus || !searchInput || !searchBtn || !clearBtn || !publishedFilter || !categoryFilter || !sortSelect || !statusLine || !pager) {
		return;
	}

	function slugify(value) {
		let s = String(value || '').trim().toLowerCase();
		s = s.replace(/[^a-z0-9]+/g, '-');
		s = s.replace(/-+/g, '-').replace(/^-+|-+$/g, '');
		return s || 'image';
	}

	function updateUrlPreview() {
		if (!urlPreview) return;
		const secRaw = uploadSection ? uploadSection.value : '';
		const catRaw = uploadCategory ? uploadCategory.value : '';
		const titleRaw = uploadTitle ? uploadTitle.value : '';
		const sec = slugify(secRaw) || 'photos';
		const cat = slugify(catRaw) || 'general';
		const t = slugify(titleRaw) || 'image';
		urlPreview.textContent = `/${sec}/${cat}/${t}`;
	}

	let allItems = [];
	let searchTerm = '';
	let currentPage = 1;
	const PAGE_SIZE = 30;

	function setCategoryOptions(items) {
		const current = categoryFilter.value || 'all';
		const cats = new Set();
		for (const it of items) {
			const c = String(it?.category || '').trim();
			if (!c) continue;
			const cl = c.toLowerCase();
			if (cl === 'portrait' || cl === 'story') continue;
			cats.add(c);
		}
		const sorted = Array.from(cats).sort((a, b) => a.localeCompare(b));
		categoryFilter.innerHTML = '';
		categoryFilter.append(el('option', { value: 'all' }, ['All']));
		for (const c of sorted) {
			categoryFilter.append(el('option', { value: c }, [humanizeCategory(c) || c]));
		}
		categoryFilter.value = sorted.includes(current) ? current : 'all';
	}

	function setUploadSuggestions(items) {
		if (!categoryUploadList || !materialsUploadList) return;
		const cats = new Set();
		const mats = new Set();
		for (const it of items || []) {
			const c = String(it?.category || '').trim();
			if (c) {
				const cl = c.toLowerCase();
				if (cl !== 'portrait' && cl !== 'story') cats.add(c);
			}
			const arr = Array.isArray(it?.materials) ? it.materials : [];
			for (const m of arr) {
				const s = String(m || '').trim();
				if (s) mats.add(s);
			}
		}
		const sortedCats = Array.from(cats).sort((a, b) => a.localeCompare(b));
		const sortedMats = Array.from(mats).sort((a, b) => a.localeCompare(b));
		categoryUploadList.innerHTML = '';
		materialsUploadList.innerHTML = '';
		for (const c of sortedCats) categoryUploadList.append(el('option', { value: humanizeCategory(c) || c }));
		for (const m of sortedMats) materialsUploadList.append(el('option', { value: m }));

		if (uploadCategory && uploadCategory.getAttribute('list') !== 'categoryUploadList') {
			uploadCategory.setAttribute('list', 'categoryUploadList');
		}
		if (uploadMaterials && uploadMaterials.getAttribute('list') !== 'materialsUploadList') {
			uploadMaterials.setAttribute('list', 'materialsUploadList');
		}
		if (uploadMaterials1 && uploadMaterials1.getAttribute('list') !== 'materialsUploadList') {
			uploadMaterials1.setAttribute('list', 'materialsUploadList');
		}
		if (uploadMaterials2 && uploadMaterials2.getAttribute('list') !== 'materialsUploadList') {
			uploadMaterials2.setAttribute('list', 'materialsUploadList');
		}
		if (uploadMaterials3 && uploadMaterials3.getAttribute('list') !== 'materialsUploadList') {
			uploadMaterials3.setAttribute('list', 'materialsUploadList');
		}
	}

	function applyFilters(items) {
		let out = Array.isArray(items) ? items.slice() : [];
		out = out.filter((it) => {
			const cat = normalizeText(it?.category);
			return cat !== 'portrait' && cat !== 'story';
		});

		const pub = publishedFilter.value || 'all';
		if (pub === 'published') out = out.filter((it) => isPublished(it));
		if (pub === 'unpublished') out = out.filter((it) => !isPublished(it));

		const cat = categoryFilter.value || 'all';
		if (cat !== 'all') out = out.filter((it) => String(it?.category || '') === cat);

		out = out.filter((it) => itemMatchesSearch(it, searchTerm));

		const sort = sortSelect.value || 'newest';
		if (sort === 'title') {
			out.sort((a, b) => normalizeText(a?.title || a?.file).localeCompare(normalizeText(b?.title || b?.file)));
		} else if (sort === 'price_asc') {
			out.sort((a, b) => {
				const pa = parsePrice(a?.price);
				const pb = parsePrice(b?.price);
				if (pa === null && pb === null) return 0;
				if (pa === null) return 1;
				if (pb === null) return -1;
				return pa - pb;
			});
		} else if (sort === 'category') {
			out.sort((a, b) => normalizeText(a?.category).localeCompare(normalizeText(b?.category)));
		} else if (sort === 'published_first') {
			out.sort((a, b) => Number(isPublished(b)) - Number(isPublished(a)));
		} else if (sort === 'unpublished_first') {
			out.sort((a, b) => Number(!isPublished(b)) - Number(!isPublished(a)));
		} else {
			out.sort((a, b) => {
				const ia = Number(a?.id || 0);
				const ib = Number(b?.id || 0);
				return ib - ia;
			});
		}

		return out;
	}

	function renderPager(totalItems) {
		pager.innerHTML = '';
		const totalPages = Math.max(1, Math.ceil(totalItems / PAGE_SIZE));
		if (currentPage > totalPages) currentPage = totalPages;
		const prevBtn = el(
			'button',
			{ type: 'button', class: 'rounded border px-2 py-1 text-sm', disabled: currentPage <= 1 ? 'true' : null },
			['Prev']
		);
		const nextBtn = el(
			'button',
			{ type: 'button', class: 'rounded border px-2 py-1 text-sm', disabled: currentPage >= totalPages ? 'true' : null },
			['Next']
		);
		const label = el('span', { class: 'text-xs text-gray-600' }, [`Page ${currentPage} of ${totalPages}`]);

		prevBtn.addEventListener('click', () => {
			currentPage = Math.max(1, currentPage - 1);
			render();
		});
		nextBtn.addEventListener('click', () => {
			currentPage = Math.min(totalPages, currentPage + 1);
			render();
		});

		pager.append(prevBtn, nextBtn, label);
	}

	function renderStatus(visibleCount, totalCount) {
		const parts = [];
		const pub = publishedFilter.value || 'all';
		if (pub !== 'all') parts.push(`Published: ${pub}`);
		const cat = categoryFilter.value || 'all';
		if (cat !== 'all') parts.push(`Category: ${cat}`);
		if (searchTerm) parts.push(`Search: "${searchTerm}"`);
		const details = parts.length ? ` • ${parts.join(' • ')}` : '';
		statusLine.textContent = `Showing ${visibleCount} of ${totalCount}${details}`;
	}

	function renderListItem(item) {
		const file = item?.file || '';
		const titleText = item?.title || file;
		const descText = item?.description || file;
		const priceText = item?.price || file;
		const isPub = isPublished(item);

		const thumbBase = item.thumb;
		let globalBuster = '';
		try {
			globalBuster = sessionStorage.getItem('adminPhotosBuster') || '';
		} catch {
			globalBuster = '';
		}
		const versionKey = String(item?.updatedAt || globalBuster || item?.id || file || '');
		const thumbSrc = `${thumbBase}?v=${encodeURIComponent(versionKey)}`;

		const row = el('div', { class: `admin-row ${isPub ? '' : 'admin-row--muted'}`.trim() });
		const left = el('div', { class: 'admin-row-left' });
		const main = el('div', { class: 'admin-row-main' });
		const right = el('div', { class: 'admin-row-actions' });

		const img = el('img', {
			src: thumbSrc,
			alt: titleText,
			class: `admin-row-thumb ${isPub ? '' : 'admin-row-thumb--muted'}`.trim(),
			width: '80',
			height: '80',
		});
		let retries = 0;
		img.addEventListener('error', () => {
			if (retries >= 6) return;
			retries += 1;
			setTimeout(() => {
				img.src = `${thumbBase}?v=${Date.now()}-${retries}`;
			}, 300 * retries);
		});

		const titleEl = el('div', { class: 'text-sm font-medium truncate text-black', title: titleText }, [titleText]);
		const descriptionEl = el('div', { class: 'text-sm font-medium truncate text-black', title: descText }, [descText]);
		const metaRow = el('div', { class: 'mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-xs text-gray-600' });
		const categoryEl = el('span', { class: 'truncate' }, [humanizeCategory(item.category) || item.category || '']);
		const dotEl = el('span', { class: 'text-gray-400' }, ['•']);
		const pubEl = isPub
			? el('span', { class: 'admin-state admin-state--published' }, ['Published'])
			: el('span', { class: 'admin-state admin-state--unpublished' }, ['Unpublished']);

		const priceEl = el('div', { class: 'text-sm font-medium truncate', title: priceText }, [priceText]);
		const editBtn = el('a', { class: 'text-xs underline text-gray-700', href: `/admin/photos-edit?file=${encodeURIComponent(file)}` }, [
			'Edit',
		]);

		metaRow.append(categoryEl, dotEl, pubEl);
		main.append(titleEl, metaRow, descriptionEl);
		left.append(img, main);
		right.append(priceEl, editBtn);
		row.append(left, right);
		return row;
	}

	function render() {
		list.innerHTML = '';
		const filtered = applyFilters(allItems);
		renderStatus(filtered.length, allItems.length);
		renderPager(filtered.length);

		if (allItems.length === 0) {
			list.append(el('div', { class: 'text-sm text-gray-600' }, ['No uploads yet.']));
			return;
		}
		if (filtered.length === 0) {
			list.append(el('div', { class: 'text-sm text-gray-600' }, ['No matches.']));
			return;
		}

		const start = (currentPage - 1) * PAGE_SIZE;
		const pageItems = filtered.slice(start, start + PAGE_SIZE);
		for (const item of pageItems) {
			list.append(renderListItem(item));
		}
	}

	async function loadImages() {
		let items;
		try {
			items = await getImages();
		} catch {
			allItems = [];
			currentPage = 1;
			render();
			return;
		}
		if (!Array.isArray(items)) items = [];
		allItems = items;
		setCategoryOptions(allItems);
		setUploadSuggestions(allItems);
		currentPage = 1;
		render();
	}

	uploadForm.addEventListener('submit', async (e) => {
		e.preventDefault();
		if (!(await requireSession())) return;
		uploadStatus.textContent = 'Uploading...';
		if (uploadMaterials) {
			const parts = [uploadMaterials1?.value, uploadMaterials2?.value, uploadMaterials3?.value]
				.map((v) => String(v || '').trim())
				.filter(Boolean);
			uploadMaterials.value = parts.join(', ');
		}

		const fd = new FormData(uploadForm);
		const file = fd.get('file');
		if (!(file instanceof File) || file.size === 0) {
			uploadStatus.textContent = 'Please choose an image file.';
			return;
		}

		try {
			await uploadImage({
				file,
				section: String(fd.get('section') || '').trim() || undefined,
				title: String(fd.get('title') || '').trim() || undefined,
				description: String(fd.get('description') || '').trim() || undefined,
				price: String(fd.get('price') || '').trim() || undefined,
				category: String(fd.get('category') || '').trim() || undefined,
				tags: String(fd.get('tags') || '').trim() || undefined,
				materials: String(fd.get('materials') || '').trim() || undefined,
				isPublished: String(fd.get('isPublished') || '').trim().toLowerCase() !== 'false',
				isFeatured: String(fd.get('isFeatured') || '').trim().toLowerCase() === 'true',
			});
		} catch (e2) {
			const maybeStatus = e2 && typeof e2 === 'object' && 'status' in e2 ? e2.status : undefined;
			if (maybeStatus === 401) {
				window.location.href = '/admin/auth';
				return;
			}
			let msg = 'Upload failed.';
			const maybeDetail = e2 && typeof e2 === 'object' && 'detail' in e2 ? e2.detail : undefined;
			if (maybeDetail && typeof maybeDetail === 'object' && 'detail' in maybeDetail && typeof maybeDetail.detail === 'string') {
				msg = maybeDetail.detail;
			} else if (typeof maybeDetail === 'string') {
				msg = maybeDetail;
			}
			uploadStatus.textContent = msg;
			return;
		}

		uploadStatus.textContent = 'Uploaded.';
		uploadForm.reset();
		updateUrlPreview();
		syncFeaturedState();
		setTimeout(() => loadImages(), 400);
		setTimeout(() => (uploadStatus.textContent = ''), 2000);
	});

	function syncFeaturedState() {
		if (!uploadIsPublished || !uploadIsFeatured) return;
		if (!uploadIsPublished.checked) {
			uploadIsFeatured.checked = false;
			uploadIsFeatured.disabled = true;
		} else {
			uploadIsFeatured.disabled = false;
		}
	}

	if (uploadIsPublished) {
		uploadIsPublished.addEventListener('change', () => syncFeaturedState());
		syncFeaturedState();
	}

	if (uploadSection) uploadSection.addEventListener('input', () => updateUrlPreview());
	if (uploadCategory) uploadCategory.addEventListener('input', () => updateUrlPreview());
	if (uploadTitle) uploadTitle.addEventListener('input', () => updateUrlPreview());
	updateUrlPreview();

	function runSearch() {
		searchTerm = String(searchInput.value || '').trim();
		currentPage = 1;
		render();
	}

	searchBtn.addEventListener('click', () => runSearch());
	searchInput.addEventListener('keydown', (e) => {
		if (e.key === 'Enter') {
			e.preventDefault();
			runSearch();
		}
	});

	clearBtn.addEventListener('click', () => {
		searchTerm = '';
		searchInput.value = '';
		publishedFilter.value = 'all';
		categoryFilter.value = 'all';
		sortSelect.value = 'newest';
		currentPage = 1;
		render();
	});

	publishedFilter.addEventListener('change', () => {
		currentPage = 1;
		render();
	});
	categoryFilter.addEventListener('change', () => {
		currentPage = 1;
		render();
	});
	sortSelect.addEventListener('change', () => {
		currentPage = 1;
		render();
	});

	requireSession().then((ok) => {
		if (ok) loadImages();
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
