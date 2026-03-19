import { byId } from '../lib/dom.js';
import { setStatus } from '../lib/status.js';
import { requireSession, redirectIfUnauthorized } from '../lib/auth.js';

import { deleteImage, getStory, saveStoryApi } from './story/api.js';
import {
	clearPending,
	extractStoryItems,
	getSelected,
	normalizeStory,
	newId,
	syncSelectedFromForm,
	toBackendStory,
	ensureSelected,
} from './story/model.js';
import { renderAll, renderPreview, renderSelect } from './story/render.js';
import { deleteUnreferencedImages, handleSelectedFile, uploadPendingImages } from './story/images.js';

function collectNodes() {
	return {
		storyTitle: byId('storyTitle'),
		storyBody: byId('storyBody'),
		materialNote: byId('materialNote'),
		storySelect: byId('storySelect'),

		addStoryBtn: byId('addStoryBtn'),
		deleteStoryBtn: byId('deleteStoryBtn'),
		saveBtn: byId('saveBtn'),
		status: byId('status'),
		uploadImageBtn: byId('uploadImageBtn'),
		clearImageBtn: byId('clearImageBtn'),

		uploadFileInput: byId('uploadFileInput'),

		imageFileEl: byId('imageFile'),
		imagePreview: byId('imagePreview'),
		imagePreviewEmpty: byId('imagePreviewEmpty'),
	};
}

function hasRequiredNodes(nodes) {
	return Boolean(
		nodes.storyTitle &&
			nodes.storyBody &&
			nodes.materialNote &&
			nodes.storySelect &&
			nodes.status &&
			nodes.uploadImageBtn &&
			nodes.uploadFileInput &&
			nodes.imageFileEl &&
			nodes.imagePreview &&
			nodes.imagePreviewEmpty
	);
}

function createState(nodes) {
	const state = {
		stories: [],
		selectedId: '',
		imagesToDelete: new Set(),
		redirectIfUnauthorized,

		newId,
		normalizeStory,

		getSelected: () => getSelected(state.stories, state.selectedId),
		syncSelectedFromForm: () => {
			const current = getSelected(state.stories, state.selectedId);
			syncSelectedFromForm(current, nodes);
		},

		renderSelect: () => renderSelect(nodes, state.stories, state.selectedId),
		renderPreview: (current) => renderPreview(nodes, current),
	};

	return state;
}

function render(nodes, state) {
	state.selectedId = ensureSelected(state.stories, state.selectedId);
	const current = getSelected(state.stories, state.selectedId);
	renderAll(nodes, state, current);
}

async function loadStory(nodes, state) {
	let data;
	try {
		data = await getStory();
	} catch (e) {
		if (redirectIfUnauthorized(e)) return;
		setStatus(nodes.status, 'Failed to load stories.');
		return;
	}

	const rawStories = extractStoryItems(data);
	state.stories = rawStories
		.filter((item) => item && typeof item === 'object')
		.map(normalizeStory);

	state.imagesToDelete = new Set();
	state.selectedId = state.stories[0]?.id || '';
	render(nodes, state);
}

async function saveStory(nodes, state) {
	state.syncSelectedFromForm();
	setStatus(nodes.status, 'Saving...');

	try {
		await uploadPendingImages(state);
		await saveStoryApi(state.stories.map(toBackendStory));
		await deleteUnreferencedImages(state);
	} catch (e) {
		if (redirectIfUnauthorized(e)) return;
		setStatus(nodes.status, 'Save failed.');
		return;
	}

	setStatus(nodes.status, 'Saved.');
	await loadStory(nodes, state);

	setTimeout(() => {
		if (nodes.status.textContent === 'Saved.') setStatus(nodes.status, '');
	}, 1500);
}

function init() {
	const nodes = collectNodes();
	if (!hasRequiredNodes(nodes)) return;

	const state = createState(nodes);

	nodes.storySelect.addEventListener('change', () => {
		state.syncSelectedFromForm();
		state.selectedId = nodes.storySelect.value;
		render(nodes, state);
	});

	if (nodes.addStoryBtn) {
		nodes.addStoryBtn.addEventListener('click', (e) => {
			e.preventDefault();
			state.syncSelectedFromForm();

			const id = newId();
			state.stories.push(normalizeStory({ id }));
			state.selectedId = id;
			render(nodes, state);
		});
	}

	if (nodes.deleteStoryBtn) {
		nodes.deleteStoryBtn.addEventListener('click', async (e) => {
			e.preventDefault();
			if (!state.stories.length) return;

			const idx = state.stories.findIndex((story) => story.id === state.selectedId);
			if (idx < 0) return;

			const story = state.stories[idx];
			const label = (story?.title || '').trim() || 'Untitled';
			const ok = window.confirm(`Delete story "${label}"? This cannot be undone.`);
			if (!ok) return;

			nodes.status.textContent = 'Deleting...';

			const imageFileToDelete = String(story?.imageFile || '').trim();
			if (imageFileToDelete) {
				try {
					await deleteImage(imageFileToDelete);
				} catch (err) {
					if (redirectIfUnauthorized(err)) return;
				}
			}

			clearPending(story);
			state.stories.splice(idx, 1);
			state.selectedId = state.stories[Math.max(0, idx - 1)]?.id || state.stories[0]?.id || '';
			render(nodes, state);
			await saveStory(nodes, state);
		});
	}

	;[nodes.storyTitle, nodes.storyBody, nodes.materialNote]
		.filter(Boolean)
		.forEach((el) => {
			el.addEventListener('input', () => {
				state.syncSelectedFromForm();
				renderSelect(nodes, state.stories, state.selectedId);
			});
		});

	nodes.uploadImageBtn.addEventListener('click', (e) => {
		e?.preventDefault?.();
		if (!getSelected(state.stories, state.selectedId)) {
			const id = newId();
			state.stories.push(
				normalizeStory({
					id,
					title: nodes.storyTitle.value || '',
					body: nodes.storyBody.value || '',
					materialNote: nodes.materialNote.value || '',
					imageFile: '',
				})
			);
			state.selectedId = id;
			renderSelect(nodes, state.stories, state.selectedId);
		} else {
			state.syncSelectedFromForm();
		}
		if (typeof nodes.uploadFileInput.click === 'function') nodes.uploadFileInput.click();
	});

	nodes.uploadFileInput.addEventListener('change', () => {
		const files = nodes.uploadFileInput.files;
		const file = files && files[0] ? files[0] : null;

		handleSelectedFile(file, state, nodes);
		setStatus(nodes.status, 'Image selected. It will upload when you save.');
		setTimeout(() => {
			if (nodes.status.textContent === 'Image selected. It will upload when you save.') setStatus(nodes.status, '');
		}, 1800);

		nodes.uploadFileInput.value = '';
	});

	if (nodes.clearImageBtn) {
		nodes.clearImageBtn.addEventListener('click', (e) => {
			e.preventDefault();
			const current = getSelected(state.stories, state.selectedId);
			if (!current) return;
			const existing = String(current.imageFile || '').trim();
			if (existing) state.imagesToDelete.add(existing);
			clearPending(current);
			current.imageFile = '';
			renderPreview(nodes, current);
			renderSelect(nodes, state.stories, state.selectedId);
		});
	}

	if (nodes.saveBtn) {
		nodes.saveBtn.addEventListener('click', (e) => {
			e.preventDefault();
			saveStory(nodes, state);
		});
	}

	requireSession().then((ok) => {
		if (ok) loadStory(nodes, state);
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
