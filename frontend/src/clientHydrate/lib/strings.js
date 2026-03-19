export function normalizeText(value) {
	return String(value || '').toLowerCase();
}

export function slugify(value, fallback = 'item') {
	let s = String(value || '').trim().toLowerCase();
	s = s.replace(/[^a-z0-9]+/g, '-');
	s = s.replace(/-+/g, '-').replace(/^-+|-+$/g, '');
	return s || fallback;
}

export function humanizeCategory(value) {
	const raw = String(value || '').trim();
	if (!raw) return '';

	const words = raw
		.replace(/[-_]+/g, ' ')
		.split(/\s+/g)
		.filter(Boolean)
		.map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase());

	return words.join(' ');
}