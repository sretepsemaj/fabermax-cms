import { slugify } from '../../lib/strings.js';

export function setWarnForCategory(warnEl, category) {
	if (!warnEl) return;

	const cat = String(category || '').trim().toLowerCase();
	if (cat === 'portrait') {
		warnEl.textContent =
			'Warning: category "portrait" is usually used for About page portraits and is hidden from the public gallery.';
		warnEl.classList.remove('hidden');
		return;
	}

	warnEl.classList.add('hidden');
	warnEl.textContent = '';
}

export function syncFeaturedState(isPublishedInput, isFeaturedInput) {
	if (!isPublishedInput || !isFeaturedInput) return;

	if (!isPublishedInput.checked) {
		isFeaturedInput.checked = false;
		isFeaturedInput.disabled = true;
		return;
	}

	isFeaturedInput.disabled = false;
}

export function setUrlLockState(nodes, locked) {
	const isLocked = locked === true;

	nodes.sectionInput.readOnly = isLocked;
	nodes.categoryInput.readOnly = isLocked;
	nodes.titleInput.readOnly = isLocked;

	if (!nodes.urlLockNote) return;

	nodes.urlLockNote.textContent = isLocked
		? 'URL fields are locked after creation to protect links and SEO.'
		: 'Section, category, and title create the public URL and may be locked after creation.';
}

export function updateUrlPreview(nodes, item) {
	if (!nodes.urlPreview && !nodes.slugPreview) return;

	const locked = item && item.urlLocked === true;
	const canonical = item && typeof item.canonicalPath === 'string' ? item.canonicalPath : '';
	const itemSlug = item && typeof item.slug === 'string' ? item.slug : '';

	const section = slugify(nodes.sectionInput.value, 'photos');
	const category = slugify(nodes.categoryInput.value, 'general');
	const title = slugify(nodes.titleInput.value, 'image');
	const computedPath = `/${section}/${category}/${title}`;

	if (nodes.urlPreview) {
		nodes.urlPreview.textContent = locked && canonical ? canonical : computedPath;
	}

	if (nodes.slugPreview) {
		nodes.slugPreview.textContent = `Slug: ${locked && itemSlug ? itemSlug : title}`;
	}
}
