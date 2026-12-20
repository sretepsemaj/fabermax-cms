// The editor for a slot section: a form generated from its slots (the words,
// photos, links, lists and collections people fill in), and for operators the
// layout's HTML and CSS. The slots come from the backend, which compiles the
// layout on save; after a layout change, saving brings the new fields.
import { escapeHtml, imageFields, mediaLabel, uploadCollection, uploadMediaRole } from './fields';
import { paragraphField, paragraphHelpHtml } from './paragraphHelp';
import { orionChangeHtml } from './orion';
import { linkFieldHtml, linkHref, type SitePage } from './slotLink';
import { bindStoryColors, storyColorField } from './storyColors';
import { arrangeStoryBar, storyLayout, storyPart } from './storyCard';
import { pictureCapacityFull } from './pictureLimit';
import { sectionDraws, type DrawFields } from '../../../../../designs/picture-first/draws';

export type SlotKind = 'text' | 'rich_text' | 'image' | 'link' | 'list' | 'collection';
export type SlotDef = { name: string; kind: SlotKind; fields?: SlotDef[] };
export type SlotContent = { source?: string; css?: string; values?: Record<string, unknown>; slots?: SlotDef[] };

// What a built-in layout's card tells the form: its looks; per slot ("title", "cards.title") its
// name, a hint and an example; and what one item of each list is called ("cards": "card").
export type LayoutGuide = {
	variants?: { key: string; label: string }[];
	hints?: Record<string, string>;
	examples?: Record<string, string>;
	labels?: Record<string, string>;
	item_names?: Record<string, string>;
};
export type SlotEditorOptions = { pictureFirst?: boolean; canEditLayouts: boolean; collections: string[]; template: string; layouts?: Record<string, LayoutGuide>; pages?: SitePage[] };

const field = 'rounded border px-3 py-2';

function label(name: string): string {
	const words = name.replace(/_/g, ' ');
	return words.charAt(0).toUpperCase() + words.slice(1);
}

function asObject(value: unknown): Record<string, any> {
	return value && typeof value === 'object' && !Array.isArray(value) ? (value as Record<string, any>) : {};
}

function valueField(slot: SlotDef, value: unknown, options: SlotEditorOptions, guide: LayoutGuide = {}, path = slot.name, story = false): string {
	const head = `<div class="grid gap-2" data-slot-value="${escapeHtml(slot.name)}" data-slot-kind="${slot.kind}">`;
	const hintText = guide.hints?.[path];
	const hint = hintText ? `<span class="text-xs font-normal text-[var(--site-color-text-muted)]">${escapeHtml(hintText)}</span>` : '';
	// The example is help under the field, never grey text inside it that looks like the page's words.
	const exampleText = guide.examples?.[path] ?? '';
	const example = exampleText ? `<span class="text-xs font-normal text-[var(--site-color-text-muted)]">Example: ${escapeHtml(exampleText)}</span>` : '';
	const name = guide.labels?.[path] ?? label(slot.name);
	const linkHelp = paragraphHelpHtml(!!options.pictureFirst && options.template !== 'home' && paragraphField(slot.name));
	const title = `<div class="grid gap-0.5"><div class="text-sm font-semibold">${escapeHtml(name)}</div>${hint}</div>`;
	if (slot.kind === 'text') {
		return `${head}<label class="grid gap-1 text-sm font-semibold">${escapeHtml(name)}${hint}<input class="${field} font-normal" maxlength="300" data-slot-input value="${escapeHtml(value)}" />${linkHelp}${example}</label></div>`;
	}
	if (slot.kind === 'rich_text') {
		return `${head}<label class="grid gap-1 text-sm font-semibold">${escapeHtml(name)}${hint}<textarea class="${field} font-normal" rows="5" maxlength="5000" data-slot-input data-preserve-text>${escapeHtml(value)}</textarea><span class="text-xs font-normal text-[var(--site-color-text-muted)]">A blank line starts a new paragraph.</span>${linkHelp}${example}</label></div>`;
	}
	if (slot.kind === 'image') {
		const image = asObject(value);
		return `${head}${story ? hint : title}${imageFields(image, mediaLabel(options.template), uploadMediaRole(options.template), uploadCollection(options.template), '', false, true, options.pictureFirst || path === 'doors.photo', story ? 'story' : undefined)}</div>`;
	}
	if (slot.kind === 'link') {
		return `${head}${linkFieldHtml(story ? hint : title, asObject(value), options.pages ?? [], exampleText, path === 'doors.action' ? 'door' : options.pictureFirst && options.template === 'home', story)}</div>`;
	}
	if (slot.kind === 'collection') {
		const source = asObject(value);
		const current = String(source.collection ?? '');
		const names = current && !options.collections.includes(current) ? [current, ...options.collections] : options.collections;
		const choices = names.map((name) => `<option value="${escapeHtml(name)}" ${name === current ? 'selected' : ''}>${escapeHtml(name)}</option>`).join('');
		const byCategory = source.show === 'categories';
		const show = `<label class="grid gap-1 text-sm">Show<select class="${field}" data-slot-show><option value="pieces" ${byCategory ? '' : 'selected'}>Its pieces</option><option value="categories" ${byCategory ? 'selected' : ''}>One photo per category</option></select></label>`;
		// A category or a number of pieces to skip, set by a starter or the import, is kept on save.
		const kept = escapeHtml(JSON.stringify({ category: source.category ?? null, offset: source.offset ?? 0 }));
		return `${head}${title}<div class="grid gap-2 sm:grid-cols-[1fr_8rem]" data-slot-kept="${kept}"><label class="grid gap-1 text-sm">Collection<select class="${field}" data-slot-collection><option value="">Choose a collection</option>${choices}</select></label><label class="grid gap-1 text-sm">How many<input class="${field}" type="number" min="1" max="48" data-slot-limit value="${escapeHtml(source.limit ?? 6)}" /></label>${show}</div><span class="text-xs text-[var(--site-color-text-muted)]">Shows the pieces of that collection, or its categories, kept up to date.</span></div>`;
	}
	const items = Array.isArray(value) ? value : [];
	const fields = slot.fields ?? [];
	const one = guide.item_names?.[slot.name] ?? 'item';
	const itemHtml = (item: unknown) => listItem(fields, asObject(item), options, guide, path, one);
	return `${head}${title}<div class="grid gap-3" data-slot-items data-slot-item-name="${escapeHtml(one)}">${items.map(itemHtml).join('')}</div><button type="button" class="justify-self-start rounded border px-3 py-1 text-sm" data-slot-list-action="add">Add ${/^[aeiou]/i.test(one) ? 'an' : 'a'} ${escapeHtml(one)}</button><template data-slot-item-template>${itemHtml({})}</template></div>`;
}

function listItem(fields: SlotDef[], item: Record<string, unknown>, options: SlotEditorOptions, guide: LayoutGuide, list: string, one: string): string {
	const buttons = ['up', 'down', 'remove']
		.map((action) => `<button type="button" class="rounded border px-2 py-1 text-xs" data-slot-list-action="${action}" aria-label="${action === 'remove' ? 'Remove' : action === 'up' ? 'Move up' : 'Move down'} this ${escapeHtml(one)}">${action === 'up' ? '↑' : action === 'down' ? '↓' : 'Remove'}</button>`)
		.join('');
	// Its number is written by numberListItems, as items are added, moved and removed.
	const heading = `<div class="text-sm font-semibold" data-slot-item-heading>${escapeHtml(one.charAt(0).toUpperCase() + one.slice(1))}</div>`;
	return `<div class="grid gap-3 rounded border border-[var(--admin-color-field-border)] p-3" data-slot-item><div class="flex items-center justify-between gap-2">${heading}<div class="flex gap-2">${buttons}</div></div>${fields.map((slot) => valueField(slot, item[slot.name], options, guide, `${list}.${slot.name}`)).join('')}</div>`;
}

/** "Card 1", "Card 2"... on each list's items, in their order now. */
export function numberListItems(root: ParentNode): void {
	root.querySelectorAll<HTMLElement>('[data-slot-items]').forEach((items) => {
		const one = items.dataset.slotItemName || 'item';
		const name = one.charAt(0).toUpperCase() + one.slice(1);
		Array.from(items.children).forEach((item, index) => {
			const heading = item.querySelector(':scope > div > [data-slot-item-heading]');
			if (heading) heading.textContent = `${name} ${index + 1}`;
		});
	});
}

function layoutEditor(content: SlotContent, canEdit: boolean): string {
	const source = escapeHtml(content.source ?? '');
	const css = escapeHtml(content.css ?? '');
	// Site owners keep the layout as stored (read from the mount's data, never
	// through a text box, which would drop a leading line break).
	if (!canEdit) return '';
	return `${orionChangeHtml()}<details class="grid gap-2 rounded border border-dashed p-3"><summary class="cursor-pointer text-sm font-semibold">Layout (HTML and CSS), operators only</summary><div class="mt-3 grid gap-3"><label class="grid gap-1 text-sm">HTML with slots<textarea class="${field} font-mono text-xs" rows="12" spellcheck="false" data-slot-source data-preserve-text>${source}</textarea></label><label class="grid gap-1 text-sm">CSS (theme variables only; scoped to this section)<textarea class="${field} font-mono text-xs" rows="8" spellcheck="false" data-slot-css data-preserve-text>${css}</textarea></label><p class="text-xs text-[var(--site-color-text-muted)]">Save the page to check the layout and bring its new slots into the form above.</p></div></details>`;
}

function lookField(guide: LayoutGuide, chosen: unknown): string {
	const variants = guide.variants ?? [];
	if (variants.length < 2) return '';
	const current = variants.some((variant) => variant.key === chosen) ? chosen : variants[0].key;
	const choices = variants.map((variant) => `<option value="${escapeHtml(variant.key)}" ${variant.key === current ? 'selected' : ''}>${escapeHtml(variant.label)}</option>`).join('');
	return `<label class="grid gap-1 text-sm font-semibold">Look<select class="${field} font-normal" data-slot-variant>${choices}</select></label>`;
}

/** @clause DES-CRD-2, DES-CRD-3 */
function storyLook(settings: Record<string, unknown>): string {
	const select = (name: string, key: string, choices: Record<string, string>) => {
		const options = Object.entries({ '': 'Same as site', ...choices }).map(([value, text]) =>
			`<option value="${value}"${value === settings[key] ? ' selected' : ''}>${text}</option>`).join('');
		return `<label class="grid gap-1 text-sm font-semibold">${name}<select class="${field} font-normal" data-story-choice="${key}">${options}</select></label>`;
	};
	return select('Picture size', 'picture_size', { half: 'Half and half', larger: 'Picture larger' })
		+ select('Picture side', 'picture_side', { left: 'Left', right: 'Right' })
		+ select('Words line up', 'words_align', { left: 'Left', center: 'Centre' })
		+ select('Words size', 'words_size', { smaller: 'Smaller', normal: 'Normal', larger: 'Larger' })
		+ storyColorField(settings.words_color);
}

export function slotEditorHtml(content: SlotContent, options: SlotEditorOptions, guide: LayoutGuide = {}, settings: Record<string, unknown> = {}, layout = ''): string {
	const slots = Array.isArray(content.slots) ? content.slots : [];
	const values = asObject(content.values);
	if (options.pictureFirst && layout === storyLayout) {
		const storyGuide = { ...guide, labels: { ...guide.labels, eyebrow: 'Small label', title: 'Heading', story: 'Text' } };
		const render = (name: string) => {
			const slot = slots.find(s => s.name === name);
			return slot ? valueField(slot, values[name], options, storyGuide, name, true) : '';
		};
		const parts = storyPart('Picture', render('photo'))
			+ storyPart('Words', ['eyebrow', 'title', 'story'].map(render).join(''))
			+ storyPart('Button', render('action'));
		return (parts ? `<div class="grid gap-4" data-slot-fields data-story-fields>${parts}</div>` : '') + storyPart('Look', storyLook(settings));
	}
	const form = slots.length
		? `<div class="grid gap-4" data-slot-fields>${slots.map((slot) => valueField(slot, values[slot.name], options, guide)).join('')}</div>`
		: '<p class="text-sm text-[var(--site-color-text-muted)]" data-slot-fields>Save the page to see this layout’s fields.</p>';
	const look = options.pictureFirst ? '' : lookField(guide, settings.variant);
	return `${look}${form}${layoutEditor(content, options.canEditLayouts && !options.pictureFirst)}`;
}

function parsed(text: string | undefined): Record<string, any> {
	try {
		return asObject(JSON.parse(text || '{}'));
	} catch {
		return {};
	}
}

/** The section's layout key, as its card's layout choice says. */
function cardLayout(mount: HTMLElement): string {
	const card = mount.closest<HTMLElement>('[data-section-editor-card]');
	return card?.querySelector<HTMLSelectElement>('[data-section-layout-select]')?.value || card?.dataset.sectionLayout || '';
}

/** Filter list schemas too, so newly cloned items have only drawable controls. */
function drawnSlots(slots: SlotDef[], fields: DrawFields): SlotDef[] {
	return slots.filter(slot => slot.name in fields).map(slot => ({ ...slot,
		...(slot.kind === 'list' && Array.isArray(fields[slot.name]) ? { fields: drawnSlots(slot.fields ?? [], (fields[slot.name] as DrawFields[])[0]) } : {}),
	}));
}

/** Fill every slot editor mount under `root` that is not built yet. */
export function buildSlotEditors(root: ParentNode, options: Omit<SlotEditorOptions, 'template'> & { template: string }): void {
	root.querySelectorAll<HTMLElement>('[data-slot-editor]:not([data-slot-built])').forEach((mount) => {
		const content = parsed(mount.dataset.slotContent) as SlotContent;
		const card = mount.closest<HTMLElement>('[data-section-editor-card]');
		const layout = cardLayout(mount);
		const guide = options.layouts?.[layout] ?? {};
		if (options.pictureFirst) {
			const fields = sectionDraws(options.template, 'slot_section', layout, content.values) ?? {};
			if (card && layout === storyLayout) arrangeStoryBar(card);
			content.slots = drawnSlots(content.slots ?? [], fields);
		}
		mount.innerHTML = slotEditorHtml(content, options, guide, parsed(card?.dataset.sectionSettings), layout);
		bindStoryColors(mount);
		mount.dataset.slotBuilt = '';
		numberListItems(mount);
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
		const href = linkHref(wrapper);
		return labelText || href ? { label: labelText, target_type: 'external_url', page_id: null, href } : null;
	}
	if (kind === 'collection') {
		const collection = wrapper.querySelector<HTMLSelectElement>('[data-slot-collection]')?.value.trim() ?? '';
		const limit = Number(input('[data-slot-limit]')?.value || 6);
		const show = wrapper.querySelector<HTMLSelectElement>('[data-slot-show]')?.value === 'categories' ? 'categories' : 'pieces';
		const kept = readKept(wrapper.querySelector<HTMLElement>('[data-slot-kept]')?.dataset.slotKept);
		return collection ? { collection, limit: Number.isFinite(limit) ? Math.round(limit) : 6, show, ...kept } : null;
	}
	const items = wrapper.querySelector(':scope > [data-slot-items]');
	return Array.from(items?.children ?? []).map((item) => readValues(item));
}

function readValues(container: Element): Record<string, unknown> {
	const values: Record<string, unknown> = {};
	const directFields = container.hasAttribute('data-story-fields') ? ':scope > [data-story-part] > [data-slot-value]' : ':scope > [data-slot-value]';
	container.querySelectorAll<HTMLElement>(directFields).forEach((wrapper) => {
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
		if (wrapper.dataset.slotValue === 'doors' && cardLayout(wrapper) === 'slot_section.doorways' && items.children.length >= 4) return true;
		if (wrapper.dataset.slotValue === 'sections' && cardLayout(wrapper) === 'slot_section.picture_scenes' && pictureCapacityFull(editor)) return true;
		const template = wrapper.querySelector<HTMLTemplateElement>(':scope > template[data-slot-item-template]');
		if (template) items.appendChild(template.content.cloneNode(true));
		(window as any).initImagePathPickers?.(items);
	} else {
		const item = button.closest('[data-slot-item]');
		if (action === 'remove') item?.remove();
		if (action === 'up') item?.previousElementSibling?.before(item);
		if (action === 'down') item?.nextElementSibling?.after(item);
	}
	numberListItems(wrapper);
	editor.dispatchEvent(new Event('input', { bubbles: true }));
	return true;
}

/** A section's settings as stored, with the look chosen in its card. */
export function readSectionSettings(card: Element): Record<string, unknown> {
	const settings: Record<string, unknown> = parsed((card as HTMLElement).dataset.sectionSettings);
	const look = card.querySelector<HTMLSelectElement>('[data-slot-variant]');
	if (look) settings.variant = look.value;
	card.querySelectorAll<HTMLSelectElement | HTMLInputElement>('[data-story-choice]').forEach(select => {
		const key = select.dataset.storyChoice!;
		if (select.value) settings[key] = select.value;
		else delete settings[key];
	});
	return settings;
}

function readKept(text: string | undefined): { category?: string; offset?: number } {
	try {
		const kept = JSON.parse(text || '{}') as { category?: unknown; offset?: unknown };
		return {
			...(typeof kept.category === 'string' && kept.category ? { category: kept.category } : {}),
			...(typeof kept.offset === 'number' && kept.offset > 0 ? { offset: kept.offset } : {}),
		};
	} catch {
		return {};
	}
}
