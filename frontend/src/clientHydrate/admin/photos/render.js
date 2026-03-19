import { createEl } from '../../lib/dom.js';
import { setStatus } from '../../lib/status.js';
import { humanizeCategory } from '../../lib/strings.js';
import { isPublished, buildThumbSrc } from './helpers.js';

export function renderPager(nodes, state, totalItems, render) {
	nodes.pager.innerHTML = '';

	const totalPages = Math.max(1, Math.ceil(totalItems / state.pageSize));
	if (state.currentPage > totalPages) {
		state.currentPage = totalPages;
	}

	const prevBtn = createEl(
		'button',
		{
			type: 'button',
			class: 'rounded border px-2 py-1 text-sm',
			disabled: state.currentPage <= 1 ? 'true' : null,
		},
		['Prev'],
	);

	const nextBtn = createEl(
		'button',
		{
			type: 'button',
			class: 'rounded border px-2 py-1 text-sm',
			disabled: state.currentPage >= totalPages ? 'true' : null,
		},
		['Next'],
	);

	const label = createEl('span', { class: 'text-xs text-gray-600' }, [`Page ${state.currentPage} of ${totalPages}`]);

	prevBtn.addEventListener('click', () => {
		state.currentPage = Math.max(1, state.currentPage - 1);
		render();
	});

	nextBtn.addEventListener('click', () => {
		state.currentPage = Math.min(totalPages, state.currentPage + 1);
		render();
	});

	nodes.pager.append(prevBtn, nextBtn, label);
}

export function renderStatus(nodes, state, visibleCount, totalCount) {
	const parts = [];

	const publishedValue = nodes.publishedFilter.value || 'all';
	if (publishedValue !== 'all') {
		parts.push(`Published: ${publishedValue}`);
	}

	const categoryValue = nodes.categoryFilter.value || 'all';
	if (categoryValue !== 'all') {
		parts.push(`Category: ${categoryValue}`);
	}

	if (state.searchTerm) {
		parts.push(`Search: "${state.searchTerm}"`);
	}

	const detailText = parts.length ? ` • ${parts.join(' • ')}` : '';
	setStatus(nodes.statusLine, `Showing ${visibleCount} of ${totalCount}${detailText}`);
}

export function renderListItem(item) {
	const file = item?.file || '';
	const titleText = item?.title || file;
	const descriptionText = item?.description || file;
	const priceText = item?.price || file;
	const published = isPublished(item);
	
	const row = createEl('div', {
		class: `border border-gray-700 rounded flex items-center ${published ? '' : 'admin-row--muted'}`.trim(),
	});
	const center = createEl('div', { class: 'flex flex-col flex-1 min-w-0' });
	const left = createEl('div', { class: 'admin-row-left pr-3' });
	const main = createEl('div', { class: 'admin-row-main flex flex-col md:flex-row items-start md:items-center' });
	const main2 = createEl('div', { class: 'admin-row-main2 flex-1 min-w-0' });
	const right = createEl('div', { class: 'admin-row-actions p-4 ml-auto text-center flex flex-col items-end justify-center' });
	const image = createEl('img', {
		src: buildThumbSrc(item),
		alt: titleText,
		class: `shrink-0 w-[100px] h-[100px] object-cover ${published ? '' : 'admin-row-thumb--muted'}`.trim(),
		width: '100',
		height: '100',
	});

	let retries = 0;
	image.addEventListener('error', () => {
		if (retries >= 6) return;
		retries += 1;

		setTimeout(() => {
			const thumbBase = String(item?.thumb || '');
			image.src = `${thumbBase}?v=${Date.now()}-${retries}`;
		}, 300 * retries);
	});

	const titleEl = createEl(
		'div',
		{ class: 'text-sm line-clamp-1 md:text-lg font-medium text-black', title: titleText },
		[titleText],
	);

	const metaRow = createEl('div', {
		class: 'mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-xs text-gray-600 md:mt-0 md:ml-6',
	});

	const categoryEl = createEl('span', { class: 'truncate' }, [humanizeCategory(item.category) || item.category || '']);
	const dotEl = createEl('span', { class: 'text-gray-400' }, ['•']);
	const publishedEl = published
		? createEl('span', { class: 'admin-state admin-state--published' }, ['Published'])
		: createEl('span', { class: 'admin-state admin-state--unpublished' }, ['Unpublished']);

	const descriptionEl = createEl('div', { class: 'text-xs md:text-sm line-clamp-2 text-black', title: descriptionText }, [
		descriptionText,
	]);

	const priceEl = createEl('div', { class: 'p-1 text-sm font-medium truncate', title: priceText }, [priceText]);

	const editBtn = createEl(
		'a',
		{
			class: 'py-1 px-1 rounded border border-gray-300 text-xs text-gray-700',
			href: `/admin/photosEdit?file=${encodeURIComponent(file)}`,
		},
		['Edit'],
	);

	metaRow.append(categoryEl, dotEl, publishedEl);
	center.append(main, main2);
	main.append(titleEl, metaRow);
	main2.append(descriptionEl)
	left.append(image);
	right.append(priceEl, editBtn);
	row.append(left, center, right);

	return row;
}

export function renderList(nodes, state, filtered, render) {
	nodes.list.innerHTML = '';

	renderStatus(nodes, state, filtered.length, state.allItems.length);
	renderPager(nodes, state, filtered.length, render);

	if (state.allItems.length === 0) {
		nodes.list.append(createEl('div', { class: 'text-sm text-gray-600' }, ['No uploads yet.']));
		return;
	}

	if (filtered.length === 0) {
		nodes.list.append(createEl('div', { class: 'text-sm text-gray-600' }, ['No matches.']));
		return;
	}

	const start = (state.currentPage - 1) * state.pageSize;
	const pageItems = filtered.slice(start, start + state.pageSize);

	for (const item of pageItems) {
		nodes.list.append(renderListItem(item));
	}
}
