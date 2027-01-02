// Slot definitions come from the backend; only their drawn values are editable.
import { escapeHtml, imageFields, mediaLabel, uploadCollection, uploadMediaRole } from './fields';
import { paragraphField, paragraphHelpHtml } from './paragraphHelp';
import { linkFieldHtml, linkHref, type SitePage } from './slotLink';
import { bindStoryColors, storyColorField } from './storyColors';
import { arrangeStoryBar, doorsLayout, storyLayout, storyPart } from './storyCard';
import { pictureCapacityFull } from './pictureLimit';
import { sectionDraws, type DrawFields } from '../../../../../site/draws';

export type SlotKind = 'text' | 'rich_text' | 'image' | 'link' | 'list' | 'collection';
export type SlotDef = { name: string; kind: SlotKind; fields?: SlotDef[] };
export type SlotContent = { source?: string; css?: string; values?: Record<string, unknown>; slots?: SlotDef[] };

// What a built-in layout's card tells the form: per slot ("title", "cards.title") its
// name, a hint and an example; and what one item of each list is called ("cards": "card").
export type LayoutGuide = {
	hints?: Record<string, string>;
	examples?: Record<string, string>;
	labels?: Record<string, string>;
	item_names?: Record<string, string>;
};
export type SlotEditorOptions = { pictureFirst?: boolean; collections: string[]; template: string; layouts?: Record<string, LayoutGuide>; pages?: SitePage[] };

const field = 'rounded border px-3 py-2';
// Remember a control's initial representation, not just its saved value. A
// historical link/blank may not have a matching choice in today's picker.
const initialInputs = new WeakMap<Element, string>();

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
		// A door's picture is shown large, with Choose, Change and Remove, like the story's. @clause DES-CRD-6
		const large = story || (options.pictureFirst && path === 'doors.photo');
		return `${head}${story ? hint : title}${imageFields(image, mediaLabel(options.template), uploadMediaRole(options.template), uploadCollection(options.template), '', false, true, options.pictureFirst || path === 'doors.photo', large ? 'story' : undefined)}</div>`;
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
	// In a card set out in parts, the part's heading names the list.
	return `${head}${story ? hint : title}<div class="grid gap-3" data-slot-items data-slot-item-name="${escapeHtml(one)}">${items.map(itemHtml).join('')}</div><button type="button" class="justify-self-start rounded border px-3 py-1 text-sm" data-slot-list-action="add">Add ${/^[aeiou]/i.test(one) ? 'an' : 'a'} ${escapeHtml(one)}</button><template data-slot-item-template>${itemHtml({})}</template></div>`;
}

function listItem(fields: SlotDef[], item: Record<string, unknown>, options: SlotEditorOptions, guide: LayoutGuide, list: string, one: string): string {
	const buttons = ['up', 'down', 'remove']
		.map((action) => `<button type="button" class="rounded border px-2 py-1 text-xs" data-slot-list-action="${action}" aria-label="${action === 'remove' ? 'Remove' : action === 'up' ? 'Move up' : 'Move down'} this ${escapeHtml(one)}">${action === 'up' ? '↑' : action === 'down' ? '↓' : 'Remove'}</button>`)
		.join('');
	// Its number is written by numberListItems, as items are added, moved and removed.
	const heading = `<div class="text-sm font-semibold" data-slot-item-heading>${escapeHtml(one.charAt(0).toUpperCase() + one.slice(1))}</div>`;
	return `<div class="grid gap-3 rounded border border-[var(--admin-color-field-border)] p-3" data-slot-item data-saved-item="${escapeHtml(JSON.stringify(item))}"><div class="flex items-center justify-between gap-2">${heading}<div class="flex gap-2">${buttons}</div></div>${fields.map((slot) => valueField(slot, item[slot.name], options, guide, `${list}.${slot.name}`)).join('')}</div>`;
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

/** One Look choice, "Same as site" first; only another choice is saved. @clause DES-CRD-2 */
function lookChoice(settings: Record<string, unknown>, name: string, key: string, choices: Record<string, string>): string {
	const options = Object.entries({ '': 'Same as site', ...choices }).map(([value, text]) =>
		`<option value="${value}"${value === settings[key] ? ' selected' : ''}>${text}</option>`).join('');
	return `<label class="grid gap-1 text-sm font-semibold">${name}<select class="${field} font-normal" data-story-choice="${key}">${options}</select></label>`;
}

/** @clause DES-CRD-2, DES-CRD-3 */
function storyLook(settings: Record<string, unknown>): string {
	const select = (name: string, key: string, choices: Record<string, string>) => lookChoice(settings, name, key, choices);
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
	if (options.pictureFirst && layout === doorsLayout) {
		// @clause DES-CRD-6, DES-CRD-7
		const slot = slots.find(s => s.name === 'doors');
		const doors = slot ? storyPart('Doors', valueField(slot, values.doors, options, guide, 'doors', true)) : '';
		return (doors ? `<div class="grid gap-4" data-slot-fields data-story-fields>${doors}</div>` : '')
			+ storyPart('Look', lookChoice(settings, 'Doors position', 'doors_position', { centre: 'Centre', low: 'Low' }));
	}
	const form = slots.length
		? `<div class="grid gap-4" data-slot-fields>${slots.map((slot) => valueField(slot, values[slot.name], options, guide)).join('')}</div>`
		: '<p class="text-sm text-[var(--site-color-text-muted)]" data-slot-fields>Save the page to see this layout’s fields.</p>';
	return form;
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
			const fields = sectionDraws(options.template, 'slot_section', layout) ?? {};
			if (card && layout === storyLayout) arrangeStoryBar(card);
			if (card && layout === doorsLayout) arrangeStoryBar(card, doorsLayout, 'Doors');
			content.slots = drawnSlots(content.slots ?? [], fields);
		}
		mount.innerHTML = slotEditorHtml(content, options, guide, parsed(card?.dataset.sectionSettings), layout);
		for (const wrapper of mount.querySelectorAll<HTMLElement>('[data-slot-value]:not([data-slot-kind="list"])')) {
			initialInputs.set(wrapper, JSON.stringify(readValue(wrapper, undefined)));
		}
		bindStoryColors(mount);
		mount.dataset.slotBuilt = '';
		numberListItems(mount);
	});
	(window as any).initImagePathPickers?.(root);
}

function readValue(wrapper: HTMLElement, saved: unknown): unknown {
	const kind = wrapper.dataset.slotKind as SlotKind;
	const input = (selector: string) => wrapper.querySelector<HTMLInputElement | HTMLTextAreaElement>(selector);
	if (kind === 'text') return input('[data-slot-input]')?.value.trim() ?? '';
	if (kind === 'rich_text') return input('[data-slot-input]')?.value ?? '';
	if (kind === 'image') {
		const path = input('[data-section-image-field="path"]')?.value.trim() ?? '';
		if (!path) return null;
		const image: Record<string, unknown> = { ...asObject(saved), source: 'path', path, alt: input('[data-section-image-field="alt"]')?.value.trim() ?? '' };
		return image;
	}
	if (kind === 'link') {
		const labelText = input('[data-slot-link="label"]')?.value.trim() ?? '';
		const href = linkHref(wrapper);
		const before = asObject(saved);
		if (before.href === href && before.label === labelText) return before;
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
	return Array.from(items?.children ?? []).map(item => readValues(item, parsed((item as HTMLElement).dataset.savedItem)));
}

function readValues(container: Element, saved: Record<string, unknown>): Record<string, unknown> {
	// Unoffered keys travel with the section (or its list item across a move).
	const values = { ...saved };
	const directFields = container.hasAttribute('data-story-fields') ? ':scope > [data-story-part] > [data-slot-value]' : ':scope > [data-slot-value]';
	container.querySelectorAll<HTMLElement>(directFields).forEach((wrapper) => {
		const name = wrapper.dataset.slotValue!;
		if (initialInputs.has(wrapper) && initialInputs.get(wrapper) === JSON.stringify(readValue(wrapper, undefined))) return;
		const value = readValue(wrapper, saved[name]);
		if (value !== null && value !== '') values[name] = value;
		else delete values[name];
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
		...stored,
		values: fields ? readValues(fields, stored.values ?? {}) : (stored.values ?? {}),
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
