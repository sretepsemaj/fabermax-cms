import { byId } from '../lib/dom.js';
import { setStatus } from '../lib/status.js';
import { requireSession, redirectIfUnauthorized } from '../lib/auth.js';
import { getErrorMessage } from '../lib/errors.js';

import { getImages, uploadImage } from './photos/api.js';
import { applyFilters } from './photos/filters.js';
import { renderList } from './photos/render.js';
import {
	buildMaterialsValue,
	buildUploadPayload,
} from './photos/helpers.js';
import {
	updateUrlPreview,
	syncFeaturedState,
	setCategoryOptions,
	setUploadSuggestions,
} from './photos/form.js';

function init() {
	const nodes = {
		list: byId('list'),
		uploadForm: byId('uploadForm'),
		uploadStatus: byId('uploadStatus'),
		uploadIsPublished: byId('isPublished'),
		uploadIsFeatured: byId('isFeatured'),
		uploadSection: byId('section'),
		uploadCategory: byId('category'),
		uploadTitle: byId('title'),
		uploadMaterials: byId('materials'),
		uploadMaterials1: byId('materials1'),
		uploadMaterials2: byId('materials2'),
		uploadMaterials3: byId('materials3'),
		urlPreview: byId('urlPreview'),
		categoryUploadList: byId('categoryUploadList'),
		materialsUploadList: byId('materialsUploadList'),
		searchInput: byId('searchInput'),
		searchBtn: byId('searchBtn'),
		clearBtn: byId('clearBtn'),
		publishedFilter: byId('publishedFilter'),
		categoryFilter: byId('categoryFilter'),
		sortSelect: byId('sortSelect'),
		statusLine: byId('statusLine'),
		pager: byId('pager'),
	};

	if (
		!nodes.list ||
		!nodes.uploadForm ||
		!nodes.uploadStatus ||
		!nodes.searchInput ||
		!nodes.searchBtn ||
		!nodes.clearBtn ||
		!nodes.publishedFilter ||
		!nodes.categoryFilter ||
		!nodes.sortSelect ||
		!nodes.statusLine ||
		!nodes.pager
	) {
		return;
	}

	const state = {
		allItems: [],
		searchTerm: '',
		currentPage: 1,
		pageSize: 30,
	};

	try {
		const initial = window && window.__ADMIN_PHOTOS_INITIAL_ITEMS__;
		if (Array.isArray(initial) && initial.length) {
			state.allItems = initial;
			state.currentPage = 1;
			render();
		}
	} catch {
		// ignore
	}

	function render() {
		const filtered = applyFilters(state.allItems, state, nodes);
		renderList(nodes, state, filtered, render);
	}

	async function loadImages() {
		setStatus(nodes.statusLine, 'Loading images...');

		try {
			const data = await getImages();
			state.allItems = Array.isArray(data) ? data : [];
			setCategoryOptions(nodes, state.allItems);
			setUploadSuggestions(nodes, state.allItems);
			state.currentPage = 1;
			render();
		} catch (error) {
			if (redirectIfUnauthorized(error)) return;

			state.allItems = [];
			state.currentPage = 1;
			render();
			setStatus(nodes.statusLine, 'Failed to load images.');
		}
	}

	function runSearch() {
		state.searchTerm = String(nodes.searchInput.value || '').trim();
		state.currentPage = 1;
		render();
	}

	nodes.uploadForm.addEventListener('submit', async (event) => {
		event.preventDefault();
		setStatus(nodes.uploadStatus, 'Uploading...');

		if (nodes.uploadMaterials) {
			nodes.uploadMaterials.value = buildMaterialsValue(nodes);
		}

		const payload = buildUploadPayload(nodes);

		if (!(payload.file instanceof File) || payload.file.size === 0) {
			setStatus(nodes.uploadStatus, 'Please choose an image file.');
			return;
		}

		try {
			await uploadImage(payload);
		} catch (error) {
			if (redirectIfUnauthorized(error)) return;
			setStatus(nodes.uploadStatus, getErrorMessage(error, 'Upload failed.'));
			return;
		}

		setStatus(nodes.uploadStatus, 'Uploaded.');
		nodes.uploadForm.reset();
		updateUrlPreview(nodes);
		syncFeaturedState(nodes);

		setTimeout(() => loadImages(), 400);
		setTimeout(() => setStatus(nodes.uploadStatus, ''), 2000);
	});

	if (nodes.uploadIsPublished) {
		nodes.uploadIsPublished.addEventListener('change', () => syncFeaturedState(nodes));
		syncFeaturedState(nodes);
	}

	if (nodes.uploadSection) {
		nodes.uploadSection.addEventListener('input', () => updateUrlPreview(nodes));
	}

	if (nodes.uploadCategory) {
		nodes.uploadCategory.addEventListener('input', () => updateUrlPreview(nodes));
	}

	if (nodes.uploadTitle) {
		nodes.uploadTitle.addEventListener('input', () => updateUrlPreview(nodes));
	}

	updateUrlPreview(nodes);

	nodes.searchBtn.addEventListener('click', () => runSearch());

	nodes.searchInput.addEventListener('keydown', (event) => {
		if (event.key === 'Enter') {
			event.preventDefault();
			runSearch();
		}
	});

	nodes.clearBtn.addEventListener('click', () => {
		state.searchTerm = '';
		nodes.searchInput.value = '';
		nodes.publishedFilter.value = 'all';
		nodes.categoryFilter.value = 'all';
		nodes.sortSelect.value = 'newest';
		state.currentPage = 1;
		render();
	});

	nodes.publishedFilter.addEventListener('change', () => {
		state.currentPage = 1;
		render();
	});

	nodes.categoryFilter.addEventListener('change', () => {
		state.currentPage = 1;
		render();
	});

	nodes.sortSelect.addEventListener('change', () => {
		state.currentPage = 1;
		render();
	});

	requireSession().then((ok) => {
		if (ok) {
			if (!state.allItems.length) loadImages();
		}
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
