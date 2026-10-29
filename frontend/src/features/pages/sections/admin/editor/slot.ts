// The editor for a slot section: a form generated from its slots (the words,
// photos, links, lists and collections people fill in), and for operators the
// layout's HTML and CSS. The slots come from the backend, which compiles the
// layout on save; after a layout change, saving brings the new fields.
import { escapeHtml, imageFields, mediaLabel, uploadCollection, uploadMediaRole } from './fields';
import { orionChangeHtml } from './orion';

export type SlotKind = 'text' | 'rich_text' | 'image' | 'link' | 'list' | 'collection';
export type SlotDef = { name: string; kind: SlotKind; fields?: SlotDef[] };
export type SlotContent = { source?: string; css?: string; values?: Record<string, unknown>; slots?: SlotDef[] };

export type SlotEditorOptions = { canEditLayouts: boolean; collections: string[]; template: string };

const field = 'rounded border px-3 py-2';

function label(name: string): string {
	const words = name.replace(/_/g, ' ');
	return words.charAt(0).toUpperCase() + words.slice(1);
}

function asObject(value: unknown): Record<string, any> {
	return value && typeof value === 'object' && !Array.isArray(value) ? (value as Record<string, any>) : {};
}

function valueField(slot: SlotDef, value: unknown, options: SlotEditorOptions): string {
	const head = `<div class="grid gap-2" data-slot-value="${escapeHtml(slot.name)}" data-slot-kind="${slot.kind}">`;
	const title = `<div class="text-sm font-semibold">${escapeHtml(label(slot.name))}</div>`;
	if (slot.kind === 'text') {
		return `${head}<label class="grid gap-1 text-sm font-semibold">${escapeHtml(label(slot.name))}<input class="${field} font-normal" maxlength="300" data-slot-input value="${escapeHtml(value)}" /></label></div>`;
	}
	if (slot.kind === 'rich_text') {
		return `${head}<label class="grid gap-1 text-sm font-semibold">${escapeHtml(label(slot.name))}<textarea class="${field} font-normal" rows="5" maxlength="5000" data-slot-input data-preserve-text>${escapeHtml(value)}</textarea><span class="text-xs font-normal text-[var(--site-color-text-muted)]">A blank line starts a new paragraph.</span></label></div>`;
	}
	if (slot.kind === 'image') {
		const image = asObject(value);
		return `${head}${title}${imageFields(image, mediaLabel(options.template), uploadMediaRole(options.template), uploadCollection(options.template))}</div>`;
	}
	if (slot.kind === 'link') {
		const link = asObject(value);
		return `${head}${title}<div class="grid gap-2 sm:grid-cols-2"><label class="grid gap-1 text-sm">Label<input class="${field}" data-slot-link="label" value="${escapeHtml(link.label)}" /></label><label class="grid gap-1 text-sm">Address<input class="${field}" data-slot-link="href" value="${escapeHtml(link.href)}" placeholder="/about or https://..." /></label></div></div>`;
	}
	if (slot.kind === 'collection') {
		const source = asObject(value);
		const listId = `slot-collections-${Math.random().toString(36).slice(2, 8)}`;
		const options_ = options.collections.map((name) => `<option value="${escapeHtml(name)}"></option>`).join('');
		return `${head}${title}<div class="grid gap-2 sm:grid-cols-[1fr_8rem]"><label class="grid gap-1 text-sm">Collection<input class="${field}" list="${listId}" data-slot-collection value="${escapeHtml(source.collection)}" placeholder="earrings" /><datalist id="${listId}">${options_}</datalist></label><label class="grid gap-1 text-sm">How many<input class="${field}" type="number" min="1" max="48" data-slot-limit value="${escapeHtml(source.limit ?? 6)}" /></label></div><span class="text-xs text-[var(--site-color-text-muted)]">Shows the pieces of that collection, kept up to date.</span></div>`;
	}
	const items = Array.isArray(value) ? value : [];
	const fields = slot.fields ?? [];
	const itemHtml = (item: unknown) => listItem(fields, asObject(item), options);
	return `${head}${title}<div class="grid gap-3" data-slot-items>${items.map(itemHtml).join('')}</div><button type="button" class="justify-self-start rounded border px-3 py-1 text-sm" data-slot-list-action="add">Add item</button><template data-slot-item-template>${itemHtml({})}</template></div>`;
}

function listItem(fields: SlotDef[], item: Record<string, unknown>, options: SlotEditorOptions): string {
	const buttons = ['up', 'down', 'remove']
		.map((action) => `<button type="button" class="rounded border px-2 py-1 text-xs" data-slot-list-action="${action}">${action === 'up' ? '↑' : action === 'down' ? '↓' : 'Remove'}</button>`)
		.join('');
	return `<div class="grid gap-3 rounded border border-[var(--admin-color-field-border)] p-3" data-slot-item><div class="flex justify-end gap-2">${buttons}</div>${fields.map((slot) => valueField(slot, item[slot.name], options)).join('')}</div>`;
}

function layoutEditor(content: SlotContent, canEdit: boolean): string {
	const source = escapeHtml(content.source ?? '');
	const css = escapeHtml(content.css ?? '');
	// Site owners keep the layout as stored (read from the mount's data, never
	// through a text box, which would drop a leading line break).
	if (!canEdit) return '';
	return `${orionChangeHtml()}<details class="grid gap-2 rounded border border-dashed p-3"><summary class="cursor-pointer text-sm font-semibold">Layout (HTML and CSS), operators only</summary><div class="mt-3 grid gap-3"><label class="grid gap-1 text-sm">HTML with slots<textarea class="${field} font-mono text-xs" rows="12" spellcheck="false" data-slot-source data-preserve-text>${source}</textarea></label><label class="grid gap-1 text-sm">CSS (theme variables only; scoped to this section)<textarea class="${field} font-mono text-xs" rows="8" spellcheck="false" data-slot-css data-preserve-text>${css}</textarea></label><p class="text-xs text-[var(--site-color-text-muted)]">Save the page to check the layout and bring its new slots into the form above.</p></div></details>`;
}

export function slotEditorHtml(content: SlotContent, options: SlotEditorOptions): string {
	const slots = Array.isArray(content.slots) ? content.slots : [];
	const values = asObject(content.values);
	const form = slots.length
		? `<div class="grid gap-4" data-slot-fields>${slots.map((slot) => valueField(slot, values[slot.name], options)).join('')}</div>`
		: '<p class="text-sm text-[var(--site-color-text-muted)]" data-slot-fields>Save the page to see this layout’s fields.</p>';
	return `${form}${layoutEditor(content, options.canEditLayouts)}`;
}

/** Fill every slot editor mount under `root` that is not built yet. */
export function buildSlotEditors(root: ParentNode, options: Omit<SlotEditorOptions, 'template'> & { template: string }): void {
	root.querySelectorAll<HTMLElement>('[data-slot-editor]:not([data-slot-built])').forEach((mount) => {
		let content: SlotContent = {};
		try {
			content = JSON.parse(mount.dataset.slotContent || '{}') as SlotContent;
		} catch {
			content = {};
		}
		mount.innerHTML = slotEditorHtml(content, options);
		mount.dataset.slotBuilt = '';
	});
	(window as any).initImagePathPickers?.(root);
}

function readValue(wrapper: HTMLElement): unknown {
	const kind = wrapper.dataset.slotKind as SlotKind;
	const input = (selector: string) => wrapper.querySelector<HTMLInputElement | HTMLTextAreaElement>(selector);
	if (kind === 'text') return input('[data-slot-input]')?.value.trim() ?? '';
	if (kind === 'rich_text') return input('[data-slot-input]')?.value ?? '';
	if (kind === 'image') {
		const path = input('[data-section-image-field="path"]')?.value.trim() ?? '';
		if (!path) return null;
		const href = input('[data-section-image-link] [data-section-action-field="href"]')?.value.trim() ?? '';
		const image: Record<string, unknown> = { source: 'path', path, alt: input('[data-section-image-field="alt"]')?.value.trim() ?? '' };
		if (href) image.link = { label: '', target_type: 'external_url', page_id: null, href };
		return image;
	}
	if (kind === 'link') {
		const labelText = input('[data-slot-link="label"]')?.value.trim() ?? '';
		const href = input('[data-slot-link="href"]')?.value.trim() ?? '';
		return labelText || href ? { label: labelText, target_type: 'external_url', page_id: null, href } : null;
	}
	if (kind === 'collection') {
		const collection = input('[data-slot-collection]')?.value.trim() ?? '';
		const limit = Number(input('[data-slot-limit]')?.value || 6);
		return collection ? { collection, limit: Number.isFinite(limit) ? Math.round(limit) : 6 } : null;
	}
	const items = wrapper.querySelector(':scope > [data-slot-items]');
	return Array.from(items?.children ?? []).map((item) => readValues(item));
}

function readValues(container: Element): Record<string, unknown> {
	const values: Record<string, unknown> = {};
	container.querySelectorAll<HTMLElement>(':scope > [data-slot-value]').forEach((wrapper) => {
		const value = readValue(wrapper);
		if (value !== null && value !== '') values[wrapper.dataset.slotValue || ''] = value;
	});
	return values;
}

/** A slot section card's content, as the page stores it: the layout, its CSS and the values. */
export function readSlotContent(card: Element): Record<string, unknown> {
	const mount = card.querySelector<HTMLElement>('[data-slot-editor]');
	const stored = (() => {
		try {
			return JSON.parse(mount?.dataset.slotContent || '{}') as SlotContent;
		} catch {
			return {} as SlotContent;
		}
	})();
	const fields = mount?.querySelector('div[data-slot-fields]');
	return {
		source: mount?.querySelector<HTMLTextAreaElement>('[data-slot-source]')?.value ?? stored.source ?? '',
		css: mount?.querySelector<HTMLTextAreaElement>('[data-slot-css]')?.value ?? stored.css ?? '',
		values: fields ? readValues(fields) : (stored.values ?? {}),
	};
}

/** Add, move and remove list items; tells the editor to save its form state after each change. */
export function handleSlotListClick(target: HTMLElement, editor: HTMLElement): boolean {
	const button = target.closest<HTMLElement>('[data-slot-list-action]');
	if (!button) return false;
	const wrapper = button.closest<HTMLElement>('[data-slot-kind="list"]');
	const items = wrapper?.querySelector(':scope > [data-slot-items]');
	if (!wrapper || !items) return true;
	const action = button.dataset.slotListAction;
	if (action === 'add') {
		const template = wrapper.querySelector<HTMLTemplateElement>(':scope > template[data-slot-item-template]');
		if (template) items.appendChild(template.content.cloneNode(true));
		(window as any).initImagePathPickers?.(items);
	} else {
		const item = button.closest('[data-slot-item]');
		if (action === 'remove') item?.remove();
		if (action === 'up') item?.previousElementSibling?.before(item);
		if (action === 'down') item?.nextElementSibling?.after(item);
	}
	editor.dispatchEvent(new Event('input', { bubbles: true }));
	return true;
}
