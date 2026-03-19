import { createEl } from '../../lib/dom.js';
import { humanizeCategory, slugify } from '../../lib/strings.js';

export function updateUrlPreview(nodes) {
	if (!nodes.urlPreview) return;

	const section = slugify(nodes.uploadSection?.value || '') || 'photos';
	const category = slugify(nodes.uploadCategory?.value || '') || 'general';
	const title = slugify(nodes.uploadTitle?.value || '') || 'image';

	nodes.urlPreview.textContent = `/${section}/${category}/${title}`;
}

export function syncFeaturedState(nodes) {
	if (!nodes.uploadIsPublished || !nodes.uploadIsFeatured) return;

	if (!nodes.uploadIsPublished.checked) {
		nodes.uploadIsFeatured.checked = false;
		nodes.uploadIsFeatured.disabled = true;
		return;
	}

	nodes.uploadIsFeatured.disabled = false;
}

export function setCategoryOptions(nodes, items) {
	const current = nodes.categoryFilter.value || 'all';
	const categories = new Set();

	for (const item of items) {
		const category = String(item?.category || '').trim();
		if (!category) continue;

		const lower = category.toLowerCase();
		if (lower === 'portrait' || lower === 'story') continue;

		categories.add(category);
	}

	const sorted = Array.from(categories).sort((a, b) => a.localeCompare(b));

	nodes.categoryFilter.innerHTML = '';
	nodes.categoryFilter.append(createEl('option', { value: 'all' }, ['All']));

	for (const category of sorted) {
		nodes.categoryFilter.append(
			createEl('option', { value: category }, [humanizeCategory(category) || category]),
		);
	}

	nodes.categoryFilter.value = sorted.includes(current) ? current : 'all';
}

export function setUploadSuggestions(nodes, items) {
	if (!nodes.categoryUploadList || !nodes.materialsUploadList) return;

	const categories = new Set();
	const materials = new Set();

	for (const item of items || []) {
		const category = String(item?.category || '').trim();
		if (category) {
			const lower = category.toLowerCase();
			if (lower !== 'portrait' && lower !== 'story') {
				categories.add(category);
			}
		}

		const materialList = Array.isArray(item?.materials) ? item.materials : [];
		for (const material of materialList) {
			const value = String(material || '').trim();
			if (value) materials.add(value);
		}
	}

	const sortedCategories = Array.from(categories).sort((a, b) => a.localeCompare(b));
	const sortedMaterials = Array.from(materials).sort((a, b) => a.localeCompare(b));

	nodes.categoryUploadList.innerHTML = '';
	nodes.materialsUploadList.innerHTML = '';

	for (const category of sortedCategories) {
		nodes.categoryUploadList.append(createEl('option', { value: humanizeCategory(category) || category }));
	}

	for (const material of sortedMaterials) {
		nodes.materialsUploadList.append(createEl('option', { value: material }));
	}

	if (nodes.uploadCategory && nodes.uploadCategory.getAttribute('list') !== 'categoryUploadList') {
		nodes.uploadCategory.setAttribute('list', 'categoryUploadList');
	}

	if (nodes.uploadMaterials1 && nodes.uploadMaterials1.getAttribute('list') !== 'materialsUploadList') {
		nodes.uploadMaterials1.setAttribute('list', 'materialsUploadList');
	}

	if (nodes.uploadMaterials2 && nodes.uploadMaterials2.getAttribute('list') !== 'materialsUploadList') {
		nodes.uploadMaterials2.setAttribute('list', 'materialsUploadList');
	}

	if (nodes.uploadMaterials3 && nodes.uploadMaterials3.getAttribute('list') !== 'materialsUploadList') {
		nodes.uploadMaterials3.setAttribute('list', 'materialsUploadList');
	}
}
