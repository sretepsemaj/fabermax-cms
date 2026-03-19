import { slugify } from '../../lib/strings.js';

export function isPublished(item) {
	if (item && typeof item.isPublished === 'boolean') return item.isPublished;
	return true;
}

export function parsePrice(value) {
	const cleaned = String(value || '')
		.replace(/\$/g, '')
		.replace(/[^0-9.]+/g, '')
		.trim();

	if (!cleaned) return null;

	const num = Number(cleaned);
	return Number.isFinite(num) ? num : null;
}

export function buildThumbSrc(item) {
	const thumbBase = String(item?.thumb || '');
	let globalBuster = '';

	try {
		globalBuster = sessionStorage.getItem('adminPhotosBuster') || '';
	} catch {
		globalBuster = '';
	}

	const versionKey = String(item?.updatedAt || globalBuster || item?.id || item?.file || '');
	return `${thumbBase}?v=${encodeURIComponent(versionKey)}`;
}

export function buildMaterialsValue(nodes) {
	return [nodes.uploadMaterials1?.value, nodes.uploadMaterials2?.value, nodes.uploadMaterials3?.value]
		.map((value) => String(value || '').trim())
		.filter(Boolean)
		.join(', ');
}

export function buildUploadPayload(nodes) {
	const formData = new FormData(nodes.uploadForm);
	const file = formData.get('file');

	return {
		file,
		section: String(formData.get('section') || '').trim() || undefined,
		title: String(formData.get('title') || '').trim() || undefined,
		description: String(formData.get('description') || '').trim() || undefined,
		price: String(formData.get('price') || '').trim() || undefined,
		category: String(formData.get('category') || '').trim() || undefined,
		tags: String(formData.get('tags') || '').trim() || undefined,
		materials: String(formData.get('materials') || '').trim() || undefined,
		isPublished: nodes.uploadIsPublished ? nodes.uploadIsPublished.checked : true,
		isFeatured: nodes.uploadIsFeatured ? nodes.uploadIsFeatured.checked : false,
	};
}

export function buildUrlPreviewValue(nodes) {
	const section = slugify(nodes.uploadSection?.value || '') || 'photos';
	const category = slugify(nodes.uploadCategory?.value || '') || 'general';
	const title = slugify(nodes.uploadTitle?.value || '') || 'image';

	return `/${section}/${category}/${title}`;
}
