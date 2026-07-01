type RegistryEntry = {
	type: string;
	defaultLayout: string;
	defaultContent: Record<string, unknown>;
};

function sectionId(): string {
	return `sec_${Math.random().toString(36).slice(2, 10)}`;
}

function inputValue(el: Element | null): string {
	if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement) return el.value.trim();
	return '';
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
}

function updateMoveButtons(editor: HTMLElement): void {
	const items = Array.from(editor.querySelectorAll('[data-page-section]'));
	items.forEach((item, index) => {
		(item.querySelector('[data-section-move="up"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === 0);
		(item.querySelector('[data-section-move="down"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === items.length - 1);
	});
}

function matchingEditor(editor: HTMLElement, id: string): HTMLElement | null {
	return editor.querySelector(`[data-section-editor-card][data-section-id="${CSS.escape(id)}"]`);
}

function createSummaryItem(section: Record<string, unknown>, label: string): HTMLElement {
	const item = document.createElement('div');
	item.className = 'grid gap-2 rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-4';
	item.dataset.pageSection = '';
	item.dataset.sectionId = String(section.id || '');
	item.dataset.sectionType = String(section.type || '');
	item.dataset.sectionLayout = String(section.layout || '');
	item.innerHTML = `<div class="flex flex-wrap items-start justify-between gap-3"><div><div class="text-sm font-semibold">${label}</div><div class="text-xs text-[var(--site-color-text-muted)]">${section.layout}</div></div><div class="flex flex-wrap gap-2"><button type="button" class="rounded border px-2 py-1 text-xs" data-section-move="up">Move up</button><button type="button" class="rounded border px-2 py-1 text-xs" data-section-move="down">Move down</button><button type="button" class="rounded border border-red-200 px-2 py-1 text-xs text-red-700" data-section-delete>Delete</button></div></div><div class="text-sm text-[var(--site-color-text-muted)]" data-section-summary>New section</div>`;
	return item;
}

function createEditorCard(section: Record<string, any>, registry: Record<string, RegistryEntry>): HTMLElement {
	const card = document.createElement('div');
	card.className = 'grid gap-4 rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-4';
	card.dataset.sectionEditorCard = '';
	card.dataset.sectionId = section.id;
	card.dataset.sectionType = section.type;
	card.dataset.sectionLayout = section.layout;
	const layouts = (registry[section.type]?.['layouts'] as Array<{key:string; label:string}> | undefined) || [{ key: section.layout, label: section.layout }];
	const options = layouts.map((layout) => `<option value="${layout.key}" ${layout.key === section.layout ? 'selected' : ''}>${layout.label}</option>`).join('');
	if (section.type === 'image_link_text') {
		card.innerHTML = `<div class="grid gap-2 md:grid-cols-[1fr_14rem] md:items-end"><div><div class="text-sm font-semibold">Edit Image + Link + Text</div><div class="text-xs text-[var(--site-color-text-muted)]">Section ID: ${section.id}</div></div><label class="grid gap-1 text-sm">Layout<select class="rounded border px-3 py-2" data-section-layout-select>${options}</select></label></div><div class="grid gap-4" data-section-editor data-section-id="${section.id}" data-section-type="image_link_text"><label class="grid gap-1 text-sm font-medium">Heading<input class="rounded border px-3 py-2" data-section-field="heading" value="" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body"></textarea></label><div class="grid gap-2 rounded border p-3"><div class="text-sm font-semibold">Image</div><label class="grid gap-1 text-sm">Path<input class="rounded border px-3 py-2" data-section-image-field="path" /></label><label class="grid gap-1 text-sm">Alt text<input class="rounded border px-3 py-2" data-section-image-field="alt" /></label></div><div class="grid gap-2 rounded border p-3" data-section-action="action"><div class="text-sm font-semibold">Action</div><label class="grid gap-1 text-sm">Label<input class="rounded border px-3 py-2" data-section-action-field="label" value="Learn more" /></label><label class="grid gap-1 text-sm">Target<select class="rounded border px-3 py-2" data-section-action-field="target_type"><option value="external_url">External URL</option><option value="cms_page">CMS page</option></select></label><label class="grid gap-1 text-sm">CMS page ID<input class="rounded border px-3 py-2" type="number" data-section-action-field="page_id" /></label><label class="grid gap-1 text-sm">Href<input class="rounded border px-3 py-2" data-section-action-field="href" /></label></div></div>`;
	} else {
		card.innerHTML = `<div class="grid gap-2 md:grid-cols-[1fr_14rem] md:items-end"><div><div class="text-sm font-semibold">Edit Hero</div><div class="text-xs text-[var(--site-color-text-muted)]">Section ID: ${section.id}</div></div><label class="grid gap-1 text-sm">Layout<select class="rounded border px-3 py-2" data-section-layout-select>${options}</select></label></div><div class="grid gap-4" data-section-editor data-section-id="${section.id}" data-section-type="hero"><label class="grid gap-1 text-sm font-medium">Eyebrow<input class="rounded border px-3 py-2" data-section-field="eyebrow" /></label><label class="grid gap-1 text-sm font-medium">Headline<input class="rounded border px-3 py-2" data-section-field="headline" value="Welcome" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body"></textarea></label><div class="grid gap-2 rounded border p-3"><div class="text-sm font-semibold">Image</div><label class="grid gap-1 text-sm">Path<input class="rounded border px-3 py-2" data-section-image-field="path" /></label><label class="grid gap-1 text-sm">Alt text<input class="rounded border px-3 py-2" data-section-image-field="alt" /></label></div><div class="grid gap-3 md:grid-cols-2"><div class="grid gap-2 rounded border p-3" data-section-action="primary_action"><div class="text-sm font-semibold">Primary action</div><label class="grid gap-1 text-sm">Label<input class="rounded border px-3 py-2" data-section-action-field="label" value="View gallery" /></label><label class="grid gap-1 text-sm">Target<select class="rounded border px-3 py-2" data-section-action-field="target_type"><option value="external_url">External URL</option><option value="cms_page">CMS page</option></select></label><label class="grid gap-1 text-sm">CMS page ID<input class="rounded border px-3 py-2" type="number" data-section-action-field="page_id" /></label><label class="grid gap-1 text-sm">Href<input class="rounded border px-3 py-2" data-section-action-field="href" value="/gallery" /></label></div><div class="grid gap-2 rounded border p-3" data-section-action="secondary_action"><div class="text-sm font-semibold">Secondary action</div><label class="grid gap-1 text-sm">Label<input class="rounded border px-3 py-2" data-section-action-field="label" /></label><label class="grid gap-1 text-sm">Target<select class="rounded border px-3 py-2" data-section-action-field="target_type"><option value="external_url">External URL</option><option value="cms_page">CMS page</option></select></label><label class="grid gap-1 text-sm">CMS page ID<input class="rounded border px-3 py-2" type="number" data-section-action-field="page_id" /></label><label class="grid gap-1 text-sm">Href<input class="rounded border px-3 py-2" data-section-action-field="href" /></label></div></div></div>`;
	}
	return card;
}

export function initPageSectionsEditor(root: ParentNode | null = document): void {
	root?.querySelectorAll?.('[data-page-sections-editor]').forEach((node) => {
		const editor = node as HTMLElement;
		if (editor.dataset.initialized === 'true') return;
		editor.dataset.initialized = 'true';
		const registry = JSON.parse(editor.dataset.sectionRegistry || '{}') as Record<string, RegistryEntry>;
		const form = editor.closest('form');
		const list = editor.querySelector('[data-page-section-list]') as HTMLElement | null;
		const editors = editor.querySelector('[data-page-section-editors]') as HTMLElement | null;
		if (!list || !editors) return;
		editor.addEventListener('input', () => sync(editor));
		editor.addEventListener('change', () => sync(editor));
		form?.addEventListener('submit', () => sync(editor));
		editor.addEventListener('click', (event) => {
			const target = event.target as HTMLElement | null;
			if (!target) return;
			const addButton = target.closest('[data-add-page-section]') as HTMLElement | null;
			if (addButton) {
				const type = addButton.dataset.addPageSection || 'hero';
				const layoutSelect = editor.querySelector(`[data-add-section-layout="${CSS.escape(type)}"]`) as HTMLSelectElement | null;
				const section = { id: sectionId(), type, layout: layoutSelect?.value || registry[type]?.defaultLayout || type, content: registry[type]?.defaultContent || {} };
				list.appendChild(createSummaryItem(section, type === 'image_link_text' ? 'Image + Link + Text' : 'Hero'));
				editors.appendChild(createEditorCard(section, registry));
				updateMoveButtons(editor);
				sync(editor);
				return;
			}
			const item = target.closest('[data-page-section]') as HTMLElement | null;
			if (!item) return;
			const id = item.dataset.sectionId || '';
			const editorCard = matchingEditor(editor, id);
			if (target.closest('[data-section-delete]')) {
				item.remove();
				editorCard?.remove();
				updateMoveButtons(editor);
				sync(editor);
				return;
			}
			const move = target.closest('[data-section-move]') as HTMLElement | null;
			if (move && editorCard) {
				if (move.dataset.sectionMove === 'up') {
					item.previousElementSibling?.before(item);
					editorCard.previousElementSibling?.before(editorCard);
				} else {
					item.nextElementSibling?.after(item);
					editorCard.nextElementSibling?.after(editorCard);
				}
				updateMoveButtons(editor);
				sync(editor);
			}
		});
		sync(editor);
		updateMoveButtons(editor);
	});
}
