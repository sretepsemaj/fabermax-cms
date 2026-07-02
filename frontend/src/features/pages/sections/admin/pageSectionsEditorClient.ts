type RegistryLayout = {
	key: string;
	label: string;
	description?: string;
};

type RegistryEntry = {
	type: string;
	label: string;
	description: string;
	defaultLayout: string;
	layouts: RegistryLayout[];
	defaultContent: Record<string, unknown>;
};

function sectionId(): string {
	return `sec_${Math.random().toString(36).slice(2, 10)}`;
}

function escapeHtml(value: unknown): string {
	return String(value ?? '')
		.replace(/&/g, '&amp;')
		.replace(/</g, '&lt;')
		.replace(/>/g, '&gt;')
		.replace(/"/g, '&quot;');
}

function inputValue(el: Element | null): string {
	if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement) return el.value.trim();
	return '';
}

function actionLabel(action: unknown): string {
	if (!action || typeof action !== 'object') return '';
	const raw = action as Record<string, unknown>;
	return [raw.label, raw.href].every(Boolean) ? String(raw.label || '') : '';
}

function readAction(root: Element): Record<string, unknown> {
	const pageIdRaw = inputValue(root.querySelector('[data-section-action-field="page_id"]'));
	const pageId = pageIdRaw ? Number(pageIdRaw) : null;
	return {
		label: inputValue(root.querySelector('[data-section-action-field="label"]')),
		target_type: inputValue(root.querySelector('[data-section-action-field="target_type"]')) === 'cms_page' ? 'cms_page' : 'external_url',
		page_id: Number.isFinite(pageId) ? pageId : null,
		href: inputValue(root.querySelector('[data-section-action-field="href"]')),
	};
}

function readContent(card: Element): Record<string, unknown> {
	const content: Record<string, unknown> = {};
	card.querySelectorAll('[data-section-field]').forEach((field) => {
		const key = (field as HTMLElement).dataset.sectionField || '';
		if (key) content[key] = inputValue(field);
	});
	const imagePath = inputValue(card.querySelector('[data-section-image-field="path"]'));
	const imageAlt = inputValue(card.querySelector('[data-section-image-field="alt"]'));
	if (card.querySelector('[data-section-image-field]')) {
		content.image = { source: 'path', path: imagePath, alt: imageAlt };
	}
	card.querySelectorAll('[data-section-action]').forEach((actionRoot) => {
		const key = (actionRoot as HTMLElement).dataset.sectionAction || '';
		if (key) content[key] = readAction(actionRoot);
	});
	return content;
}

function readSections(editor: HTMLElement): Array<Record<string, unknown>> {
	return Array.from(editor.querySelectorAll('[data-section-editor-card]')).map((card) => ({
		id: (card as HTMLElement).dataset.sectionId || sectionId(),
		type: (card as HTMLElement).dataset.sectionType || 'hero',
		layout: inputValue(card.querySelector('[data-section-layout-select]')) || (card as HTMLElement).dataset.sectionLayout || 'hero.centered',
		content: readContent(card),
	}));
}

function sync(editor: HTMLElement): void {
	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	if (!hidden) return;
	hidden.value = JSON.stringify({ schema: 'page.sections.v1', sections: readSections(editor) }, null, 2);
	refreshSummaries(editor);
}

function layoutLabel(entry: RegistryEntry | undefined, key: string): string {
	return entry?.layouts.find((layout) => layout.key === key)?.label || key;
}

function sectionSummary(card: Element): string {
	const type = (card as HTMLElement).dataset.sectionType || '';
	const content = readContent(card);
	if (type === 'image_link_text') {
		return String(content.heading || content.body || 'Image, link, and text section');
	}
	return String(content.headline || content.body || 'Hero section');
}

function sectionImageStatus(card: Element): string {
	const image = readContent(card).image as Record<string, unknown> | undefined;
	return image?.path ? 'Image set' : 'No image';
}

function sectionActionStatus(card: Element): string {
	const content = readContent(card);
	const labels = [actionLabel(content.primary_action), actionLabel(content.secondary_action), actionLabel(content.action)].filter(Boolean);
	return labels.length ? `${labels.length} link${labels.length === 1 ? '' : 's'}` : 'No link';
}

function matchingEditor(editor: HTMLElement, id: string): HTMLElement | null {
	return editor.querySelector(`[data-section-editor-card][data-section-id="${CSS.escape(id)}"]`);
}

function matchingSummary(editor: HTMLElement, id: string): HTMLElement | null {
	return editor.querySelector(`[data-page-section][data-section-id="${CSS.escape(id)}"]`);
}

function refreshSummaries(editor: HTMLElement): void {
	const registry = registryData(editor);
	const items = Array.from(editor.querySelectorAll('[data-page-section]')) as HTMLElement[];
	items.forEach((item, index) => {
		const card = matchingEditor(editor, item.dataset.sectionId || '');
		const type = item.dataset.sectionType || card?.dataset.sectionType || '';
		const layout = inputValue(card?.querySelector('[data-section-layout-select]') || null) || item.dataset.sectionLayout || '';
		item.dataset.sectionLayout = layout;
		const entry = registry[type];
		item.querySelector('[data-section-number]')!.textContent = String(index + 1);
		item.querySelector('[data-section-label]')!.textContent = entry?.label || type;
		item.querySelector('[data-section-layout-label]')!.textContent = layoutLabel(entry, layout);
		if (card) {
			item.querySelector('[data-section-summary]')!.textContent = sectionSummary(card);
			item.querySelector('[data-section-image-status]')!.textContent = sectionImageStatus(card);
			item.querySelector('[data-section-action-status]')!.textContent = sectionActionStatus(card);
		}
	});
}

function updateMoveButtons(editor: HTMLElement): void {
	const items = Array.from(editor.querySelectorAll('[data-page-section]'));
	items.forEach((item, index) => {
		(item.querySelector('[data-section-move="up"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === 0);
		(item.querySelector('[data-section-move="down"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === items.length - 1);
	});
}

function setEmptyState(editor: HTMLElement): void {
	const hasSections = Boolean(editor.querySelector('[data-section-editor-card]'));
	(editor.querySelector('[data-section-empty-state]') as HTMLElement | null)?.classList.toggle('hidden', hasSections);
}

function selectSection(editor: HTMLElement, id: string): void {
	editor.querySelectorAll('[data-page-section]').forEach((item) => {
		const active = (item as HTMLElement).dataset.sectionId === id;
		(item as HTMLElement).dataset.active = active ? 'true' : 'false';
		item.classList.toggle('border-[var(--site-color-text)]', active);
		item.classList.toggle('shadow-sm', active);
		item.classList.toggle('border-[var(--site-color-border-soft)]', !active);
	});
	editor.querySelectorAll('[data-section-editor-card]').forEach((card) => {
		const active = (card as HTMLElement).dataset.sectionId === id;
		(card as HTMLElement).dataset.active = active ? 'true' : 'false';
		card.classList.toggle('hidden', !active);
	});
	setEmptyState(editor);
}

function registryData(editor: HTMLElement): Record<string, RegistryEntry> {
	return JSON.parse(editor.dataset.sectionRegistry || '{}') as Record<string, RegistryEntry>;
}

function selectedPickerType(editor: HTMLElement): string {
	return inputValue(editor.querySelector('[data-section-type-select]')) || 'hero';
}

function selectedPickerLayout(editor: HTMLElement): string {
	return inputValue(editor.querySelector('[data-section-layout-select]'));
}

function updatePicker(editor: HTMLElement): void {
	const registry = registryData(editor);
	const type = selectedPickerType(editor);
	const entry = registry[type];
	const layoutSelect = editor.querySelector('[data-section-picker-card] [data-section-layout-select]') as HTMLSelectElement | null;
	if (!entry || !layoutSelect) return;
	layoutSelect.innerHTML = entry.layouts
		.map((layout) => `<option value="${escapeHtml(layout.key)}">${escapeHtml(layout.label)}</option>`)
		.join('');
	layoutSelect.value = entry.defaultLayout;
	(editor.querySelector('[data-section-description]') as HTMLElement | null)!.textContent = entry.description;
	updateLayoutPreview(editor);
}

function updateLayoutPreview(editor: HTMLElement): void {
	const registry = registryData(editor);
	const type = selectedPickerType(editor);
	const layoutKey = selectedPickerLayout(editor);
	const entry = registry[type];
	const layout = entry?.layouts.find((candidate) => candidate.key === layoutKey);
	const description = editor.querySelector('[data-layout-description]') as HTMLElement | null;
	if (description) description.textContent = layout?.description || '';
	const art = editor.querySelector('[data-layout-preview-art]') as HTMLElement | null;
	if (!art) return;
	const imageRight = layoutKey.includes('right');
	const imageLeft = layoutKey.includes('left');
	if (imageLeft || imageRight) {
		art.innerHTML = `<div class="grid w-full grid-cols-2 gap-3"><div class="${imageRight ? 'order-2 ' : ''}h-20 rounded bg-[var(--site-color-border-soft)]"></div><div class="grid content-center gap-2"><div class="h-3 rounded bg-[var(--site-color-text)] opacity-20"></div><div class="h-2 rounded bg-[var(--site-color-border-soft)]"></div><div class="h-6 w-16 rounded bg-[var(--site-color-button-bg)] opacity-60"></div></div></div>`;
		return;
	}
	art.innerHTML = `<div class="grid w-full max-w-44 gap-2 text-center"><div class="mx-auto h-3 w-16 rounded bg-[var(--site-color-border-soft)]"></div><div class="h-4 rounded bg-[var(--site-color-text)] opacity-20"></div><div class="mx-auto h-3 w-24 rounded bg-[var(--site-color-border-soft)]"></div><div class="mx-auto h-7 w-20 rounded bg-[var(--site-color-button-bg)] opacity-60"></div></div>`;
}

function summaryCard(section: Record<string, any>, registry: Record<string, RegistryEntry>): HTMLElement {
	const entry = registry[section.type];
	const item = document.createElement('div');
	item.className = 'grid gap-2 rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-4 text-left transition';
	item.setAttribute('role', 'button');
	item.tabIndex = 0;
	item.dataset.pageSection = '';
	item.dataset.sectionId = section.id;
	item.dataset.sectionType = section.type;
	item.dataset.sectionLayout = section.layout;
	item.dataset.active = 'false';
	item.innerHTML = `<div class="flex flex-wrap items-start justify-between gap-3"><div><div class="text-sm font-semibold"><span data-section-number></span>. <span data-section-label>${escapeHtml(entry?.label || section.type)}</span></div><div class="text-xs text-[var(--site-color-text-muted)]" data-section-layout-label>${escapeHtml(layoutLabel(entry, section.layout))}</div></div><div class="flex flex-wrap gap-2"><button type="button" class="rounded border px-2 py-1 text-xs" data-section-move="up">Move up</button><button type="button" class="rounded border px-2 py-1 text-xs" data-section-move="down">Move down</button><button type="button" class="rounded border border-red-200 px-2 py-1 text-xs text-red-700" data-section-delete>Delete</button></div></div><div class="text-sm text-[var(--site-color-text-muted)]" data-section-summary>New section</div><div class="flex flex-wrap gap-2 text-xs text-[var(--site-color-text-muted)]"><span class="rounded-full border border-[var(--site-color-border-soft)] px-2 py-1" data-section-image-status>No image</span><span class="rounded-full border border-[var(--site-color-border-soft)] px-2 py-1" data-section-action-status>No link</span></div>`;
	return item;
}

function optionsHtml(section: Record<string, any>, registry: Record<string, RegistryEntry>): string {
	const layouts = registry[section.type]?.layouts || [{ key: section.layout, label: section.layout }];
	return layouts.map((layout) => `<option value="${escapeHtml(layout.key)}" ${layout.key === section.layout ? 'selected' : ''}>${escapeHtml(layout.label)}</option>`).join('');
}

function actionFields(key: string, label: string, action: Record<string, unknown> = {}): string {
	return `<div class="grid gap-2 rounded border p-3" data-section-action="${key}"><div class="text-sm font-semibold">${label}</div><label class="grid gap-1 text-sm">Label<input class="rounded border px-3 py-2" data-section-action-field="label" value="${escapeHtml(action.label)}" /></label><label class="grid gap-1 text-sm">Target<select class="rounded border px-3 py-2" data-section-action-field="target_type"><option value="external_url" ${action.target_type !== 'cms_page' ? 'selected' : ''}>External URL</option><option value="cms_page" ${action.target_type === 'cms_page' ? 'selected' : ''}>CMS page</option></select></label><label class="grid gap-1 text-sm">CMS page ID<input class="rounded border px-3 py-2" type="number" data-section-action-field="page_id" value="${escapeHtml(action.page_id)}" /></label><label class="grid gap-1 text-sm">Href<input class="rounded border px-3 py-2" data-section-action-field="href" value="${escapeHtml(action.href)}" /></label></div>`;
}

function imageFields(image: Record<string, unknown> = {}): string {
	return `<div class="grid gap-2 rounded border p-3"><div class="text-sm font-semibold">Image</div><label class="grid gap-1 text-sm">Path<input class="rounded border px-3 py-2" data-section-image-field="path" value="${escapeHtml(image.path)}" /></label><label class="grid gap-1 text-sm">Alt text<input class="rounded border px-3 py-2" data-section-image-field="alt" value="${escapeHtml(image.alt)}" /></label></div>`;
}

function editorCard(section: Record<string, any>, registry: Record<string, RegistryEntry>): HTMLElement {
	const entry = registry[section.type];
	const content = section.content || {};
	const image = content.image || {};
	const card = document.createElement('div');
	card.className = 'grid gap-4 rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-4 hidden';
	card.dataset.sectionEditorCard = '';
	card.dataset.sectionId = section.id;
	card.dataset.sectionType = section.type;
	card.dataset.sectionLayout = section.layout;
	card.dataset.active = 'false';
	const header = `<div class="grid gap-2 md:grid-cols-[1fr_14rem] md:items-end"><div><div class="text-sm font-semibold">Edit ${escapeHtml(entry?.label || section.type)}</div><div class="text-xs text-[var(--site-color-text-muted)]">Section ID: ${escapeHtml(section.id)}</div></div><label class="grid gap-1 text-sm">Layout<select class="rounded border px-3 py-2" data-section-layout-select>${optionsHtml(section, registry)}</select></label></div>`;
	if (section.type === 'image_link_text') {
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="image_link_text"><label class="grid gap-1 text-sm font-medium">Heading<input class="rounded border px-3 py-2" data-section-field="heading" value="${escapeHtml(content.heading)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body">${escapeHtml(content.body)}</textarea></label>${imageFields(image)}${actionFields('action', 'Action', content.action)}</div>`;
		return card;
	}
	card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="hero"><label class="grid gap-1 text-sm font-medium">Eyebrow<input class="rounded border px-3 py-2" data-section-field="eyebrow" value="${escapeHtml(content.eyebrow)}" /></label><label class="grid gap-1 text-sm font-medium">Headline<input class="rounded border px-3 py-2" data-section-field="headline" value="${escapeHtml(content.headline)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body">${escapeHtml(content.body)}</textarea></label>${imageFields(image)}<div class="grid gap-3 md:grid-cols-2">${actionFields('primary_action', 'Primary action', content.primary_action)}${actionFields('secondary_action', 'Secondary action', content.secondary_action)}</div></div>`;
	return card;
}

export function initPageSectionsEditor(root: ParentNode | null = document): void {
	root?.querySelectorAll?.('[data-page-sections-editor]').forEach((node) => {
		const editor = node as HTMLElement;
		if (editor.dataset.initialized === 'true') return;
		editor.dataset.initialized = 'true';
		const registry = registryData(editor);
		const form = editor.closest('form');
		const list = editor.querySelector('[data-page-section-list]') as HTMLElement | null;
		const editors = editor.querySelector('[data-page-section-editors]') as HTMLElement | null;
		const typeSelect = editor.querySelector('[data-section-type-select]');
		const pickerLayoutSelect = editor.querySelector('[data-section-picker-card] [data-section-layout-select]');
		if (!list || !editors) return;

		typeSelect?.addEventListener('change', () => updatePicker(editor));
		pickerLayoutSelect?.addEventListener('change', () => updateLayoutPreview(editor));
		editor.addEventListener('input', () => sync(editor));
		editor.addEventListener('change', () => sync(editor));
		form?.addEventListener('submit', () => sync(editor));

		editor.addEventListener('click', (event) => {
			const target = event.target as HTMLElement | null;
			if (!target) return;
			if (target.closest('[data-add-page-section]')) {
				const type = selectedPickerType(editor);
				const entry = registry[type] || registry.hero;
				const section = {
					id: sectionId(),
					type: entry.type,
					layout: selectedPickerLayout(editor) || entry.defaultLayout,
					content: entry.defaultContent || {},
				};
				list.appendChild(summaryCard(section, registry));
				editors.appendChild(editorCard(section, registry));
				updateMoveButtons(editor);
				refreshSummaries(editor);
				selectSection(editor, section.id);
				sync(editor);
				return;
			}

			const item = target.closest('[data-page-section]') as HTMLElement | null;
			if (!item) return;
			const id = item.dataset.sectionId || '';
			const card = matchingEditor(editor, id);
			if (target.closest('[data-section-delete]')) {
				const next = item.nextElementSibling || item.previousElementSibling;
				item.remove();
				card?.remove();
				updateMoveButtons(editor);
				if (next instanceof HTMLElement) selectSection(editor, next.dataset.sectionId || '');
				else setEmptyState(editor);
				sync(editor);
				return;
			}
			const move = target.closest('[data-section-move]') as HTMLElement | null;
			if (move && card) {
				if (move.dataset.sectionMove === 'up') {
					item.previousElementSibling?.before(item);
					card.previousElementSibling?.before(card);
				} else {
					item.nextElementSibling?.after(item);
					card.nextElementSibling?.after(card);
				}
				updateMoveButtons(editor);
				refreshSummaries(editor);
				selectSection(editor, id);
				sync(editor);
				return;
			}
			selectSection(editor, id);
		});

		list.addEventListener('keydown', (event) => {
			if (event.key !== 'Enter' && event.key !== ' ') return;
			const item = (event.target as HTMLElement | null)?.closest('[data-page-section]') as HTMLElement | null;
			if (!item) return;
			event.preventDefault();
			selectSection(editor, item.dataset.sectionId || '');
		});

		updatePicker(editor);
		updateMoveButtons(editor);
		refreshSummaries(editor);
		const first = editor.querySelector('[data-page-section]') as HTMLElement | null;
		if (first) selectSection(editor, first.dataset.sectionId || '');
		else setEmptyState(editor);
		sync(editor);
	});
}
