export function getFileParam() {
	const url = new URL(window.location.href);
	return (url.searchParams.get('file') || '').trim();
}

export function csvToList(value) {
	return String(value || '')
		.split(',')
		.map((part) => part.trim())
		.filter(Boolean);
}

export function listToCsv(arr) {
	if (!Array.isArray(arr)) return '';
	return arr.filter(Boolean).join(', ');
}

export function fillMaterialsList(listEl, items) {
	if (!listEl || !Array.isArray(items)) return;

	const materials = new Set();

	for (const item of items) {
		const arr = Array.isArray(item?.materials) ? item.materials : [];
		for (const material of arr) {
			const value = String(material || '').trim();
			if (value) materials.add(value);
		}
	}

	const sorted = Array.from(materials).sort((a, b) => a.localeCompare(b));
	listEl.innerHTML = '';

	for (const material of sorted) {
		const opt = document.createElement('option');
		opt.value = material;
		listEl.append(opt);
	}
}

export function countFeatured(items) {
	if (!Array.isArray(items)) return 0;

	return (
		items.filter((item) => {
			const category = String(item?.category || '').trim().toLowerCase();
			if (category === 'portrait') return false;
			if (item && typeof item.isPublished === 'boolean' && item.isPublished === false) return false;
			if (item && typeof item.isFeatured === 'boolean') return item.isFeatured === true;
			return false;
		}).length || 0
	);
}

export function buildPatchPayload(nodes, lastLoadedItem) {
	const payload = {
		title: nodes.titleInput.value.trim(),
		section: nodes.sectionInput.value.trim(),
		description: nodes.descriptionInput.value.trim(),
		price: nodes.priceInput.value.trim(),
		category: nodes.categoryInput.value.trim(),
		tags: csvToList(nodes.tagsInput.value),
		materials: [nodes.materials1Input?.value, nodes.materials2Input?.value, nodes.materials3Input?.value]
			.map((value) => String(value || '').trim())
			.filter(Boolean),
		isPublished: Boolean(nodes.isPublishedInput.checked),
		isFeatured: Boolean(nodes.isFeaturedInput.checked),
	};

	if (lastLoadedItem && lastLoadedItem.urlLocked === true) {
		delete payload.title;
		delete payload.category;
		delete payload.section;
	}

	return payload;
}

export function clearPendingPreview(state) {
	if (!state.pendingPreviewUrl) return;

	try {
		URL.revokeObjectURL(state.pendingPreviewUrl);
	} catch {
		// ignore
	}

	state.pendingPreviewUrl = '';
}

export function setImagePreview(nodes, src, alt = '') {
	if (!nodes.preview) return;
	nodes.preview.src = src || '';
	nodes.preview.alt = alt || '';
}

export function bumpPhotosBuster() {
	try {
		sessionStorage.setItem('adminPhotosBuster', String(Date.now()));
	} catch {
		// ignore
	}
}
