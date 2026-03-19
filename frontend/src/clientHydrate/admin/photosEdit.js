import { byId } from '../lib/dom.js';
import { setStatus } from '../lib/status.js';
import { requireSession, redirectIfUnauthorized } from '../lib/auth.js';
import { getErrorMessage } from '../lib/errors.js';
import { humanizeCategory } from '../lib/strings.js';

import { getImages, getImage, patchImage, replaceImage, deleteImage } from './photosEdit/api.js';
import {
	getFileParam,
	listToCsv,
	fillMaterialsList,
	countFeatured,
	buildPatchPayload,
	clearPendingPreview,
	setImagePreview,
	bumpPhotosBuster,
} from './photosEdit/helpers.js';
import {
	setWarnForCategory,
	syncFeaturedState,
	setUrlLockState,
	updateUrlPreview,
} from './photosEdit/form.js';

function init() {
	const nodes = {
		status: byId('status'),
		editor: byId('editor'),
		preview: byId('preview'),
		fileLabel: byId('fileLabel'),
		titleLabel: byId('titleLabel'),
		warn: byId('warn'),
		replaceFileInput: byId('replaceFile'),
		editForm: byId('editForm'),
		saveStatus: byId('saveStatus'),
		deleteBtn: byId('deleteBtn'),
		sectionInput: byId('section'),
		titleInput: byId('title'),
		categoryInput: byId('category'),
		descriptionInput: byId('description'),
		priceInput: byId('price'),
		tagsInput: byId('tags'),
		materials1Input: byId('materials1'),
		materials2Input: byId('materials2'),
		materials3Input: byId('materials3'),
		materialsEditList: byId('materialsEditList'),
		isPublishedInput: byId('isPublished'),
		isFeaturedInput: byId('isFeatured'),
		featuredCountEl: byId('featuredCount'),
		urlPreview: byId('urlPreview'),
		slugPreview: byId('slugPreview'),
		urlLockNote: byId('urlLockNote'),
	};

	if (
		!nodes.status ||
		!nodes.editor ||
		!nodes.preview ||
		!nodes.fileLabel ||
		!nodes.titleLabel ||
		!nodes.warn ||
		!nodes.editForm ||
		!nodes.saveStatus ||
		!nodes.deleteBtn ||
		!nodes.sectionInput ||
		!nodes.titleInput ||
		!nodes.categoryInput ||
		!nodes.descriptionInput ||
		!nodes.priceInput ||
		!nodes.tagsInput ||
		!nodes.materials1Input ||
		!nodes.materials2Input ||
		!nodes.materials3Input ||
		!nodes.isPublishedInput ||
		!nodes.isFeaturedInput
	) {
		return;
	}

	const state = {
		currentFile: '',
		currentWebpUrl: '',
		featuredUsed: 0,
		featuredLimit: 8,
		pendingReplaceFile: null,
		pendingPreviewUrl: '',
		lastLoadedItem: null,
	};

	async function loadFeaturedCount() {
		try {
			const items = await getImages();
			fillMaterialsList(nodes.materialsEditList, items);
			state.featuredUsed = countFeatured(items);

			if (nodes.featuredCountEl) {
				nodes.featuredCountEl.textContent = `Featured slots: ${state.featuredUsed}/${state.featuredLimit}`;
			}
		} catch {
			// ignore
		}
	}

	async function load() {
		const ok = await requireSession();
		if (!ok) return;

		state.currentFile = getFileParam();
		if (!state.currentFile) {
			setStatus(nodes.status, 'Missing "file" query parameter.');
			return;
		}

		setStatus(nodes.status, 'Loading...');

		let item;
		try {
			item = await getImage(state.currentFile);
		} catch (error) {
			if (redirectIfUnauthorized(error)) return;
			setStatus(nodes.status, 'Failed to load image metadata.');
			return;
		}

		setStatus(nodes.status, '');
		nodes.editor.classList.remove('hidden');

		state.lastLoadedItem = item || null;
		state.currentWebpUrl = item?.webp || '';

		setImagePreview(nodes, state.currentWebpUrl, item?.title || item?.file || '');
		nodes.fileLabel.textContent = item?.file ? `File: ${item.file}` : '';
		nodes.titleLabel.textContent = item?.title || item?.file || '';

		nodes.sectionInput.value = item?.section || '';
		nodes.titleInput.value = item?.title || '';
		nodes.categoryInput.value = humanizeCategory(item?.category) || item?.category || '';
		nodes.descriptionInput.value = item?.description || '';
		nodes.priceInput.value = item?.price || '';
		nodes.tagsInput.value = listToCsv(item?.tags);

		const materials = Array.isArray(item?.materials) ? item.materials : [];
		nodes.materials1Input.value = materials[0] || '';
		nodes.materials2Input.value = materials[1] || '';
		nodes.materials3Input.value = materials[2] || '';

		nodes.isPublishedInput.checked = item?.isPublished !== false;
		nodes.isFeaturedInput.checked = item?.isFeatured === true;

		syncFeaturedState(nodes.isPublishedInput, nodes.isFeaturedInput);
		setWarnForCategory(nodes.warn, nodes.categoryInput.value);
		setUrlLockState(nodes, item?.urlLocked === true);
		updateUrlPreview(nodes, item);

		loadFeaturedCount();
	}

	if (nodes.replaceFileInput) {
		nodes.replaceFileInput.addEventListener('change', () => {
			const file =
				nodes.replaceFileInput.files && nodes.replaceFileInput.files[0]
					? nodes.replaceFileInput.files[0]
					: null;

			state.pendingReplaceFile = file;
			clearPendingPreview(state);

			if (!file) return;

			state.pendingPreviewUrl = URL.createObjectURL(file);
			setImagePreview(nodes, state.pendingPreviewUrl, file.name || '');
		});
	}

	nodes.sectionInput.addEventListener('input', () => updateUrlPreview(nodes, state.lastLoadedItem));

	nodes.categoryInput.addEventListener('input', () => {
		setWarnForCategory(nodes.warn, nodes.categoryInput.value);
		updateUrlPreview(nodes, state.lastLoadedItem);
	});

	nodes.titleInput.addEventListener('input', () => updateUrlPreview(nodes, state.lastLoadedItem));

	nodes.isPublishedInput.addEventListener('change', () => {
		syncFeaturedState(nodes.isPublishedInput, nodes.isFeaturedInput);
	});

	nodes.editForm.addEventListener('submit', async (event) => {
		event.preventDefault();

		const ok = await requireSession();
		if (!ok || !state.currentFile) return;

		setStatus(nodes.saveStatus, 'Saving...');

		if (state.pendingReplaceFile) {
			try {
				await replaceImage(state.currentFile, state.pendingReplaceFile);
				bumpPhotosBuster();
				state.pendingReplaceFile = null;

				if (nodes.replaceFileInput) {
					nodes.replaceFileInput.value = '';
				}

				clearPendingPreview(state);

				if (state.currentWebpUrl) {
					setImagePreview(nodes, `${state.currentWebpUrl}?v=${Date.now()}`, nodes.preview.alt);
				}
			} catch (error) {
				if (redirectIfUnauthorized(error)) return;
				setStatus(nodes.saveStatus, getErrorMessage(error, 'Image replace failed.'));
				return;
			}
		}

		const payload = buildPatchPayload(nodes, state.lastLoadedItem);

		let updated;
		try {
			updated = await patchImage(state.currentFile, payload);
		} catch (error) {
			if (redirectIfUnauthorized(error)) return;
			setStatus(nodes.saveStatus, getErrorMessage(error, 'Save failed.'));
			return;
		}

		bumpPhotosBuster();

		nodes.titleLabel.textContent = updated?.title || updated?.file || '';
		nodes.preview.alt = updated?.title || updated?.file || '';
		state.lastLoadedItem = updated || state.lastLoadedItem;

		setUrlLockState(nodes, updated?.urlLocked === true);
		updateUrlPreview(nodes, updated || state.lastLoadedItem);

		nodes.isFeaturedInput.checked = updated?.isFeatured === true;
		nodes.isPublishedInput.checked = updated?.isPublished !== false;
		syncFeaturedState(nodes.isPublishedInput, nodes.isFeaturedInput);

		loadFeaturedCount();
		setStatus(nodes.saveStatus, 'Saved.');
		setTimeout(() => setStatus(nodes.saveStatus, ''), 1500);
	});

	nodes.deleteBtn.addEventListener('click', async () => {
		const ok = await requireSession();
		if (!ok || !state.currentFile) return;

		if (!confirm('Delete this image? This removes the image + metadata from disk.')) {
			return;
		}

		try {
			await deleteImage(state.currentFile);
		} catch (error) {
			if (redirectIfUnauthorized(error)) return;
			alert('Delete failed');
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
