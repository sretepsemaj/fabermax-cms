function qs(id) {
	return document.getElementById(id);
}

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

function handleUnauthorized() {
	window.location.href = '/admin/auth';
}

function newId() {
	return `story-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function escapeHtml(value) {
	return String(value || '')
		.replaceAll('&', '&amp;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;')
		.replaceAll('"', '&quot;')
		.replaceAll("'", '&#039;');
}

async function getStory() {
	const { res, data } = await apiJson('/api/content/story', { method: 'GET' });
	if (!res.ok) {
		const err = new Error('Failed to load story');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

async function saveStoryApi(items) {
	const { res, data } = await apiJson('/api/content/story', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(items),
	});
	if (!res.ok) {
		const err = new Error('Failed to save story');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

async function uploadImage(fileObj) {
	const form = new FormData();
	form.append('file', fileObj);
	form.append('title', 'story');
	form.append('category', 'story');
	form.append('isPublished', 'true');
	form.append('isFeatured', 'false');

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

async function replaceImage(existingKey, fileObj) {
	const form = new FormData();
	form.append('file', fileObj);

	const res = await fetch(`/api/images/${encodeURIComponent(existingKey)}/replace`, {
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

async function deleteImage(key) {
	const { res, data } = await apiJson(`/api/images/${encodeURIComponent(key)}`, { method: 'DELETE' });
	if (!res.ok && res.status !== 404) {
		const err = new Error('Delete failed');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return true;
}

function normalizeStory(s = {}) {
	return {
		id: String(s.id || newId()),
		title: String(s.title || ''),
		body: String(s.body || ''),
		materialNote: String(s.materialNote || ''),
		imageFile: String(s.imageFile || ''),
		pendingUpload: null,
		pendingPreviewUrl: '',
		pendingUploadName: '',
	};
}

function toBackendStory(story) {
	return {
		id: String(story.id || ''),
		title: String(story.title || ''),
		body: String(story.body || ''),
		materialNote: String(story.materialNote || ''),
		imageFile: String(story.imageFile || ''),
	};
}

function extractStoryItems(data) {
	if (Array.isArray(data)) return data;
	if (data && typeof data === 'object') {
		if (Array.isArray(data.items)) return data.items;
		if (Array.isArray(data.stories)) return data.stories;
	}
	return [];
}

function init() {
	const storyTitle = qs('storyTitle');
	const storyBody = qs('storyBody');
	const materialNote = qs('materialNote');
	const storySelect = qs('storySelect');

	const addStoryBtn = qs('addStoryBtn');
	const deleteStoryBtn = qs('deleteStoryBtn');
	const saveBtn = qs('saveBtn');
	const status = qs('status');
	const uploadImageBtn = qs('uploadImageBtn');
	const clearImageBtn = qs('clearImageBtn');

	const uploadFileInput = qs('uploadFileInput');

	const imageFileEl = qs('imageFile');
	const imagePreview = qs('imagePreview');
	const imagePreviewEmpty = qs('imagePreviewEmpty');

	if (
		!storyTitle ||
		!storyBody ||
		!materialNote ||
		!storySelect ||
		!status ||
		!uploadImageBtn ||
		!uploadFileInput ||
		!imageFileEl ||
		!imagePreview ||
		!imagePreviewEmpty
	) {
		return;
	}

	let stories = [];
	let selectedId = '';
	let imagesToDelete = new Set();

	function getSelected() {
		return stories.find((s) => s.id === selectedId) || null;
	}

	function ensureSelected() {
		if (selectedId && stories.some((s) => s.id === selectedId)) return;
		selectedId = stories[0]?.id || '';
	}

	function syncSelectedFromForm() {
		const current = getSelected();
		if (!current) return;
		current.title = storyTitle.value || '';
		current.body = storyBody.value || '';
		current.materialNote = materialNote.value || '';
	}

	function clearPending(current) {
		if (!current) return;
		try {
			if (current.pendingPreviewUrl) URL.revokeObjectURL(current.pendingPreviewUrl);
		} catch {}
		current.pendingUpload = null;
		current.pendingPreviewUrl = '';
		current.pendingUploadName = '';
	}

	function renderSelect() {
		storySelect.innerHTML = stories
			.map((story) => {
				const label = (story.title || '').trim() || 'Untitled';
				return `<option value="${escapeHtml(story.id)}">${escapeHtml(label)}</option>`;
			})
			.join('');
		if (selectedId) storySelect.value = selectedId;
	}

	async function deleteUnreferencedImages() {
		if (!imagesToDelete || imagesToDelete.size === 0) return;

		const referenced = new Set();
		for (const s of stories) {
			const key = String(s?.imageFile || '').trim();
			if (key) referenced.add(key);
		}

		for (const key of Array.from(imagesToDelete)) {
			if (!key || referenced.has(key)) continue;
			try {
				await deleteImage(key);
				imagesToDelete.delete(key);
			} catch (err) {
				if (err && typeof err === 'object' && 'status' in err && err.status === 401) {
					return handleUnauthorized();
				}
				if (err && typeof err === 'object' && 'status' in err && err.status === 404) {
					imagesToDelete.delete(key);
					continue;
				}
				// Keep going
			}
		}
	}

	function renderPreview(current) {
		imageFileEl.textContent = current?.imageFile ? `Saved image: ${current.imageFile}` : '';

		if (current?.pendingPreviewUrl) {
			imagePreview.src = current.pendingPreviewUrl;
			imagePreview.style.display = 'block';
			imagePreviewEmpty.style.display = 'none';
			return;
		}

		if (current?.imageFile) {
			imagePreview.src = `/media/webp/${current.imageFile}.webp?v=${Date.now()}`;
			imagePreview.style.display = 'block';
			imagePreviewEmpty.style.display = 'none';
			return;
		}

		imagePreview.src = '';
		imagePreview.style.display = 'none';
		imagePreviewEmpty.style.display = 'block';
	}

	function render() {
		ensureSelected();
		renderSelect();

		const hasStories = stories.length > 0;
		storySelect.disabled = !hasStories;
		if (deleteStoryBtn) deleteStoryBtn.disabled = !hasStories;
		if (clearImageBtn) clearImageBtn.disabled = !hasStories;

		if (!hasStories) {
			storyTitle.value = '';
			storyBody.value = '';
			materialNote.value = '';
			renderPreview(null);
			return;
		}

		const current = getSelected();
		if (!current) return;

		storyTitle.value = current.title || '';
		storyBody.value = current.body || '';
		materialNote.value = current.materialNote || '';

		renderPreview(current);
	}

	async function loadStory() {
		let data;
		try {
			data = await getStory();
		} catch (e) {
			if (e && typeof e === 'object' && 'status' in e && e.status === 401) return handleUnauthorized();
			status.textContent = 'Failed to load stories.';
			return;
		}

		const rawStories = extractStoryItems(data);
		stories = rawStories
			.filter((item) => item && typeof item === 'object')
			.map(normalizeStory);

		imagesToDelete = new Set();
		selectedId = stories[0]?.id || '';
		render();
	}

	function handleSelectedFile(file) {
		if (!file) return;

		let current = getSelected();
		if (!current) {
			const id = newId();
			const seeded = normalizeStory({
				id,
				title: storyTitle.value || '',
				body: storyBody.value || '',
				materialNote: materialNote.value || '',
				imageFile: '',
			});
			stories.push(seeded);
			selectedId = id;
			current = seeded;
		} else {
			syncSelectedFromForm();
		}

		clearPending(current);
		current.pendingUpload = file;
		current.pendingPreviewUrl = URL.createObjectURL(file);
		current.pendingUploadName = file.name || '';
		renderPreview(current);
		renderSelect();

		status.textContent = 'Image selected. It will upload when you save.';
		setTimeout(() => {
			if (status.textContent === 'Image selected. It will upload when you save.') status.textContent = '';
		}, 1800);
	}

	async function uploadPendingImages() {
		for (const story of stories) {
			if (!story.pendingUpload) continue;

			const existingKey = String(story.imageFile || '').trim();
			if (existingKey) {
				await replaceImage(existingKey, story.pendingUpload);
			} else {
				const resp = await uploadImage(story.pendingUpload);
				if (resp && typeof resp === 'object' && 'file' in resp) {
					story.imageFile = String(resp.file || '');
				}
			}

			clearPending(story);
		}
	}

	async function saveStory() {
		syncSelectedFromForm();
		status.textContent = 'Saving...';

		try {
			await uploadPendingImages();
			await saveStoryApi(stories.map(toBackendStory));
			await deleteUnreferencedImages();
		} catch (e) {
			if (e && typeof e === 'object' && 'status' in e && e.status === 401) return handleUnauthorized();
			status.textContent = 'Save failed.';
			return;
		}

		status.textContent = 'Saved.';
		await loadStory();

		setTimeout(() => {
			if (status.textContent === 'Saved.') status.textContent = '';
		}, 1500);
	}

	storySelect.addEventListener('change', () => {
		syncSelectedFromForm();
		selectedId = storySelect.value;
		render();
	});

	if (addStoryBtn) {
		addStoryBtn.addEventListener('click', (e) => {
			e.preventDefault();
			syncSelectedFromForm();

			const id = newId();
			stories.push(normalizeStory({ id }));
			selectedId = id;
			render();
		});
	}

	if (deleteStoryBtn) {
		deleteStoryBtn.addEventListener('click', async (e) => {
			e.preventDefault();
			if (!stories.length) return;

			const idx = stories.findIndex((story) => story.id === selectedId);
			if (idx < 0) return;

			const story = stories[idx];
			const label = (story?.title || '').trim() || 'Untitled';
			const ok = window.confirm(`Delete story "${label}"? This cannot be undone.`);
			if (!ok) return;

			status.textContent = 'Deleting...';

			const imageFileToDelete = String(story?.imageFile || '').trim();
			if (imageFileToDelete) {
				try {
					await deleteImage(imageFileToDelete);
				} catch (err) {
					if (err && typeof err === 'object' && 'status' in err && err.status === 401) {
						return handleUnauthorized();
					}
				}
			}

			clearPending(story);
			stories.splice(idx, 1);
			selectedId = stories[Math.max(0, idx - 1)]?.id || stories[0]?.id || '';
			render();
			await saveStory();
		});
	}

	;[storyTitle, storyBody, materialNote]
		.filter(Boolean)
		.forEach((el) => {
			el.addEventListener('input', () => {
				syncSelectedFromForm();
				renderSelect();
			});
		});

	uploadImageBtn.addEventListener('click', (e) => {
		e?.preventDefault?.();
		if (!getSelected()) {
			const id = newId();
			stories.push(
				normalizeStory({
					id,
					title: storyTitle.value || '',
					body: storyBody.value || '',
					materialNote: materialNote.value || '',
					imageFile: '',
				})
			);
			selectedId = id;
			renderSelect();
		} else {
			syncSelectedFromForm();
		}
		if (typeof uploadFileInput.click === 'function') uploadFileInput.click();
	});

	uploadFileInput.addEventListener('change', () => {
		const files = uploadFileInput.files;
		const file = files && files[0] ? files[0] : null;
		handleSelectedFile(file);
		uploadFileInput.value = '';
	});

	if (clearImageBtn) {
		clearImageBtn.addEventListener('click', (e) => {
			e.preventDefault();
			const current = getSelected();
			if (!current) return;
			const existing = String(current.imageFile || '').trim();
			if (existing) imagesToDelete.add(existing);
			clearPending(current);
			current.imageFile = '';
			renderPreview(current);
			renderSelect();
		});
	}

	if (saveBtn) {
		saveBtn.addEventListener('click', (e) => {
			e.preventDefault();
			saveStory();
		});
	}

	requireSession().then((ok) => {
		if (ok) loadStory();
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
