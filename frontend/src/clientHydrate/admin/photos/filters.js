import { normalizeText } from '../../lib/strings.js';
import { isPublished, parsePrice } from './helpers.js';

export function itemMatchesSearch(item, term) {
	if (!term) return true;

	const needle = normalizeText(term);
	const parts = [
		item?.title,
		item?.description,
		item?.category,
		item?.file,
		Array.isArray(item?.tags) ? item.tags.join(' ') : '',
		Array.isArray(item?.materials) ? item.materials.join(' ') : '',
	].map(normalizeText);

	return parts.some((part) => part.includes(needle));
}

export function sortItems(items, sort) {
	if (sort === 'title') {
		items.sort((a, b) => normalizeText(a?.title || a?.file).localeCompare(normalizeText(b?.title || b?.file)));
		return items;
	}

	if (sort === 'price_asc') {
		items.sort((a, b) => {
			const priceA = parsePrice(a?.price);
			const priceB = parsePrice(b?.price);

			if (priceA === null && priceB === null) return 0;
			if (priceA === null) return 1;
			if (priceB === null) return -1;

			return priceA - priceB;
		});
		return items;
	}

	if (sort === 'category') {
		items.sort((a, b) => normalizeText(a?.category).localeCompare(normalizeText(b?.category)));
		return items;
	}

	if (sort === 'published_first') {
		items.sort((a, b) => Number(isPublished(b)) - Number(isPublished(a)));
		return items;
	}

	if (sort === 'unpublished_first') {
		items.sort((a, b) => Number(!isPublished(b)) - Number(!isPublished(a)));
		return items;
	}

	items.sort((a, b) => {
		const idA = Number(a?.id || 0);
		const idB = Number(b?.id || 0);
		return idB - idA;
	});

	return items;
}

export function applyFilters(items, state, nodes) {
	let output = Array.isArray(items) ? items.slice() : [];

	output = output.filter((item) => {
		const category = normalizeText(item?.category);
		return category !== 'portrait' && category !== 'story';
	});

	const publishedValue = nodes.publishedFilter.value || 'all';
	if (publishedValue === 'published') output = output.filter((item) => isPublished(item));
	if (publishedValue === 'unpublished') output = output.filter((item) => !isPublished(item));

	const categoryValue = nodes.categoryFilter.value || 'all';
	if (categoryValue !== 'all') {
		output = output.filter((item) => String(item?.category || '') === categoryValue);
	}

	output = output.filter((item) => itemMatchesSearch(item, state.searchTerm));
	return sortItems(output, nodes.sortSelect.value || 'newest');
}
