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

function getFileParam() {
	const url = new URL(window.location.href);
	return (url.searchParams.get('file') || '').trim();
}

function csvToList(value) {
	return String(value || '')
		.split(',')
		.map((s) => s.trim())
		.filter(Boolean);
}

function listToCsv(arr) {
	if (!Array.isArray(arr)) return '';
	return arr.filter(Boolean).join(', ');
}

function setWarnForCategory(warnEl, category) {
	if (!warnEl) return;
	const cat = String(category || '').trim().toLowerCase();
	if (cat === 'portrait') {
		warnEl.textContent =
			'Warning: category "portrait" is usually used for About page portraits and is hidden from the public gallery.';
		warnEl.classList.remove('hidden');
	} else {
		warnEl.classList.add('hidden');
		warnEl.textContent = '';
	}
}

function syncFeaturedState(isPublishedInput, isFeaturedInput) {
	if (!isPublishedInput || !isFeaturedInput) return;
	if (!isPublishedInput.checked) {
		isFeaturedInput.checked = false;
		isFeaturedInput.disabled = true;
	} else {
		isFeaturedInput.disabled = false;
	}
}

async function getImages() {
	const { res, data } = await apiJson('/api/images', { method: 'GET' });
	if (!res.ok) {
		const err = new Error('Failed to load images');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

async function getImage(fileBase) {
	const { res, data } = await apiJson(`/api/images/${encodeURIComponent(fileBase)}`, { method: 'GET' });
	if (!res.ok) {
		const err = new Error('Failed to load image');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

async function patchImage(fileBase, payload) {
	const { res, data } = await apiJson(`/api/images/${encodeURIComponent(fileBase)}`, {
		method: 'PATCH',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload),
	});
	if (!res.ok) {
		const err = new Error('Failed to save');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

async function replaceImage(fileBase, fileObj) {
	const form = new FormData();
	form.append('file', fileObj);
	const res = await fetch(`/api/images/${encodeURIComponent(fileBase)}/replace`, {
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
		const err = new Error('Replace failed');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

async function deleteImage(fileBase) {
	const { res, data } = await apiJson(`/api/images/${encodeURIComponent(fileBase)}`, { method: 'DELETE' });
	if (!res.ok) {
		const err = new Error('Delete failed');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return true;
}

function parseErrorMessage(e, fallback) {
	let msg = fallback;
	try {
		if (e && typeof e === 'object' && 'detail' in e) {
			const d = e.detail;
			if (d && typeof d === 'object' && 'detail' in d && typeof d.detail === 'string') msg = d.detail;
			else if (typeof d === 'string') msg = d;
		}
	} catch {
		// ignore
	}
	return msg;
}

function init() {
	const status = document.getElementById('status');
	const editor = document.getElementById('editor');
	const preview = document.getElementById('preview');
	const fileLabel = document.getElementById('fileLabel');
	const titleLabel = document.getElementById('titleLabel');
	const warn = document.getElementById('warn');
	const replaceFileInput = document.getElementById('replaceFile');

	const editForm = document.getElementById('editForm');
	const saveStatus = document.getElementById('saveStatus');
	const deleteBtn = document.getElementById('deleteBtn');

	const titleInput = document.getElementById('title');
	const categoryInput = document.getElementById('category');
	const descriptionInput = document.getElementById('description');
	const priceInput = document.getElementById('price');
	const tagsInput = document.getElementById('tags');
	const materials1Input = document.getElementById('materials1');
	const materials2Input = document.getElementById('materials2');
	const materials3Input = document.getElementById('materials3');
	const materialsEditList = document.getElementById('materialsEditList');
	const isPublishedInput = document.getElementById('isPublished');
	const isFeaturedInput = document.getElementById('isFeatured');
	const featuredCountEl = document.getElementById('featuredCount');

	if (
		!status ||
		!editor ||
		!preview ||
		!fileLabel ||
		!titleLabel ||
		!warn ||
		!editForm ||
		!saveStatus ||
		!deleteBtn ||
		!titleInput ||
		!categoryInput ||
		!descriptionInput ||
		!priceInput ||
		!tagsInput ||
		!materials1Input ||
		!materials2Input ||
		!materials3Input ||
		!isPublishedInput ||
		!isFeaturedInput
	) {
		return;
	}

	let currentFile = '';
	let currentWebpUrl = '';
	let featuredUsed = 0;
	const FEATURED_LIMIT = 8;
	let pendingReplaceFile = null;
	let pendingPreviewUrl = '';

	function clearPendingPreview() {
		if (pendingPreviewUrl) {
			try {
				URL.revokeObjectURL(pendingPreviewUrl);
			} catch {
				// ignore
			}
			pendingPreviewUrl = '';
		}
	}

	async function loadFeaturedCount() {
		try {
			const items = await getImages();
			if (!Array.isArray(items)) return;
			if (materialsEditList) {
				const mats = new Set();
				for (const it of items) {
					const arr = Array.isArray(it?.materials) ? it.materials : [];
					for (const m of arr) {
						const s = String(m || '').trim();
						if (s) mats.add(s);
					}
				}
				const sorted = Array.from(mats).sort((a, b) => a.localeCompare(b));
				materialsEditList.innerHTML = '';
				for (const m of sorted) {
					const opt = document.createElement('option');
					opt.value = m;
					materialsEditList.append(opt);
				}
			}
			featuredUsed =
				items.filter((it) => {
					const cat = String(it?.category || '').trim().toLowerCase();
					if (cat === 'portrait') return false;
					if (it && typeof it.isPublished === 'boolean' && it.isPublished === false) return false;
					if (it && typeof it.isFeatured === 'boolean') return it.isFeatured === true;
					return false;
				}).length || 0;
			if (featuredCountEl) featuredCountEl.textContent = `Featured slots: ${featuredUsed}/${FEATURED_LIMIT}`;
		} catch {
			// ignore
		}
	}

	async function load() {
		if (!(await requireSession())) return;

		currentFile = getFileParam();
		if (!currentFile) {
			status.textContent = 'Missing "file" query parameter.';
			return;
		}

		status.textContent = 'Loading...';
		let item;
		try {
			item = await getImage(currentFile);
		} catch (e) {
			if (e && typeof e === 'object' && 'status' in e && e.status === 401) {
				window.location.href = '/admin/auth';
				return;
			}
			status.textContent = 'Failed to load image metadata.';
			return;
		}
		status.textContent = '';
		editor.classList.remove('hidden');

		currentWebpUrl = item?.webp || '';
		preview.src = currentWebpUrl;
		preview.alt = item?.title || item?.file || '';
		fileLabel.textContent = item?.file ? `File: ${item.file}` : '';
		titleLabel.textContent = item?.title || item?.file || '';

		titleInput.value = item?.title || '';
		categoryInput.value = item?.category || '';
		descriptionInput.value = item?.description || '';
		priceInput.value = item?.price || '';
		tagsInput.value = listToCsv(item?.tags);

		const mats = Array.isArray(item?.materials) ? item.materials : [];
		materials1Input.value = mats[0] || '';
		materials2Input.value = mats[1] || '';
		materials3Input.value = mats[2] || '';
		isPublishedInput.checked = item?.isPublished !== false;
		isFeaturedInput.checked = item?.isFeatured === true;
		syncFeaturedState(isPublishedInput, isFeaturedInput);
		loadFeaturedCount();

		setWarnForCategory(warn, categoryInput.value);
	}

	if (replaceFileInput) {
		replaceFileInput.addEventListener('change', () => {
			const f = replaceFileInput.files && replaceFileInput.files[0] ? replaceFileInput.files[0] : null;
			pendingReplaceFile = f;
			clearPendingPreview();
			if (f) {
				pendingPreviewUrl = URL.createObjectURL(f);
				preview.src = pendingPreviewUrl;
				preview.alt = f.name || '';
			}
		});
	}

	categoryInput.addEventListener('input', () => setWarnForCategory(warn, categoryInput.value));
	isPublishedInput.addEventListener('change', () => syncFeaturedState(isPublishedInput, isFeaturedInput));

	editForm.addEventListener('submit', async (e) => {
		e.preventDefault();
		if (!(await requireSession())) return;
		if (!currentFile) return;

		saveStatus.textContent = 'Saving...';

		if (pendingReplaceFile) {
			try {
				await replaceImage(currentFile, pendingReplaceFile);
				try {
					sessionStorage.setItem('adminPhotosBuster', String(Date.now()));
				} catch {
					// ignore
				}
				pendingReplaceFile = null;
				if (replaceFileInput) replaceFileInput.value = '';
				clearPendingPreview();
				if (currentWebpUrl) preview.src = `${currentWebpUrl}?v=${Date.now()}`;
			} catch (e2) {
				if (e2 && typeof e2 === 'object' && 'status' in e2 && e2.status === 401) {
					window.location.href = '/admin/auth';
					return;
				}
				saveStatus.textContent = parseErrorMessage(e2, 'Image replace failed.');
				return;
			}
		}

		const payload = {
			title: titleInput.value.trim(),
			description: descriptionInput.value.trim(),
			price: priceInput.value.trim(),
			category: categoryInput.value.trim(),
			tags: csvToList(tagsInput.value),
			materials: [materials1Input?.value, materials2Input?.value, materials3Input?.value]
				.map((v) => String(v || '').trim())
				.filter(Boolean),
			isPublished: Boolean(isPublishedInput.checked),
			isFeatured: Boolean(isFeaturedInput.checked),
		};

		let updated;
		try {
			updated = await patchImage(currentFile, payload);
		} catch (e3) {
			if (e3 && typeof e3 === 'object' && 'status' in e3 && e3.status === 401) {
				window.location.href = '/admin/auth';
				return;
			}
			saveStatus.textContent = parseErrorMessage(e3, 'Save failed.');
			return;
		}
		try {
			sessionStorage.setItem('adminPhotosBuster', String(Date.now()));
		} catch {
			// ignore
		}

		titleLabel.textContent = updated?.title || updated?.file || '';
		preview.alt = updated?.title || updated?.file || '';
		isFeaturedInput.checked = updated?.isFeatured === true;
		isPublishedInput.checked = updated?.isPublished !== false;
		syncFeaturedState(isPublishedInput, isFeaturedInput);
		loadFeaturedCount();
		saveStatus.textContent = 'Saved.';
		setTimeout(() => (saveStatus.textContent = ''), 1500);
	});

	deleteBtn.addEventListener('click', async () => {
		if (!(await requireSession())) return;
		if (!currentFile) return;
		if (!confirm('Delete this image? This removes the image + metadata from disk.')) return;

		try {
			await deleteImage(currentFile);
		} catch (e4) {
			if (e4 && typeof e4 === 'object' && 'status' in e4 && e4.status === 401) {
				window.location.href = '/admin/auth';
			} else {
				alert('Delete failed');
			}
			return;
		}
		window.location.href = '/admin/photos';
	});

	load().catch(() => {});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
