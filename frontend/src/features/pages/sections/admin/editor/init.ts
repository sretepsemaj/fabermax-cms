// Wires up the page sections editor: select, move, add, delete and sync.
import { sectionItem } from './cards';
import { pickerChoice, renderPicker, updatePickerDetails } from './picker';
import { inputValue, readSections, registryData, sectionId } from './read';
import { refreshSummaries } from './summary';
import { buildSlotEditors, handleSlotListClick, readSlotContent, type LayoutGuide } from './slot';
import { handleOrionClick, type OrionHandlers } from './orion';
import { handleAskClick, initAskOrion, type AskHandlers } from './ask';
import { bindSaveChecks, checkChangedField } from './checks';
import { handleLinkKindChange, type SitePage } from './slotLink';
import { pictureChoice } from '../../core/pictureSections';
import { pictureCapacityFull, pictureIncreaseAllowed, refreshPictureLimit } from './pictureLimit';
import { sectionDraws } from '../../../../../designs/picture-first/draws';
import { homeChangesAllowed, refreshHomeChoices } from './drawPolicy';

const restoreSections = new WeakMap<HTMLElement, (sections: Record<string, any>[]) => void>();

/** Keep the title choice across every section operation and submission. @clause DES-CNT-3, DES-TTL-1 */
function sync(editor: HTMLElement): void {
	// Keep both sets of fields in the DOM so switching layouts does not discard
	// unsaved text or an existing image. Only the active layout is displayed.
	editor.querySelectorAll<HTMLElement>('[data-section-editor-card][data-section-type="hero"]').forEach((card) => {
		const statement = inputValue(card.querySelector('[data-section-layout-select]')) === 'hero.statement';
		card.querySelector('[data-hero-statement-fields]')?.classList.toggle('hidden', !statement);
		card.querySelector('[data-hero-standard-fields]')?.classList.toggle('hidden', statement);
	});
	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	if (!hidden) return;
	const saved = JSON.parse(hidden.value);
	const sections = readSections(editor);
	if (editor.dataset.pictureFirst === 'true') {
		editor.querySelectorAll<HTMLElement>('[data-section-editor-card][data-section-type="content_hero"]').forEach(card => {
			const pictured = Boolean(card.querySelector<HTMLInputElement>('[data-section-image-field="path"]')?.value);
			card.querySelector('[data-section-field="eyebrow"]')?.closest('label')?.classList.toggle('hidden', !pictured);
			card.querySelector('[data-section-action="primary_action"]')?.classList.toggle('hidden', !pictured);
		});
	}
	if (!pictureIncreaseAllowed(editor, saved.sections ?? [], sections) || !homeChangesAllowed(editor, saved.sections ?? [], sections)) {
		restoreSections.get(editor)?.(saved.sections ?? []);
		refreshPictureLimit(editor);
		refreshHomeChoices(editor);
		return;
	}
	const toggle = editor.querySelector<HTMLInputElement>('[data-page-title-toggle] input[type="checkbox"]');
	const show = toggle ? toggle.checked : saved.show_page_header;
	const split = editor.querySelector<HTMLSelectElement>('select[name="picture_split"]')?.value;
	// A never-changed default stays absent; switching back from half saves the explicit choice.
	const saveSplit = split === 'half' || (split === 'picture_larger' && 'picture_split' in saved);
	hidden.value = JSON.stringify({
		schema: 'page.sections.v1',
		...(typeof show === 'boolean' ? { show_page_header: show } : {}),
		...(saveSplit ? { picture_split: split } : {}),
		sections,
	}, null, 2);
	refreshSummaries(editor);
	refreshPictureLimit(editor);
	refreshHomeChoices(editor);
}

// A deleted section leaves a line in its place with Undo, until the page is saved.
const removedSections = new WeakMap<HTMLElement, HTMLElement>();

function removedLine(item: HTMLElement): HTMLElement {
	const line = document.createElement('div');
	line.dataset.sectionRemoved = '';
	line.setAttribute('role', 'status');
	line.className = 'flex flex-wrap items-center justify-between gap-3 rounded-[var(--site-radius-card)] border border-dashed border-[var(--admin-color-field-border)] px-4 py-3 text-sm text-[var(--site-color-text-muted)]';
	const name = [item.querySelector('[data-section-label]')?.textContent, item.querySelector('[data-section-summary]')?.textContent]
		.map((part) => part?.trim())
		.filter((part, index, parts) => part && parts.indexOf(part) === index)
		.join(' · ');
	line.innerHTML = '<span><strong></strong> removed. Save the page to keep the change.</span><button type="button" class="rounded border px-3 py-1 text-sm text-[var(--site-color-text)]" data-section-undo>Undo</button>';
	// Words from the page go in as text, never as HTML.
	line.querySelector('strong')!.textContent = name || 'Section';
	removedSections.set(line, item);
	return line;
}

function updateMoveButtons(editor: HTMLElement): void {
	const items = Array.from(editor.querySelectorAll('[data-page-section]'));
	items.forEach((item, index) => {
		(item.querySelector('[data-section-move="up"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === 0);
		(item.querySelector('[data-section-move="down"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === items.length - 1);
	});
}

function updateThumbnailControls(root: ParentNode): void {
	root.querySelectorAll?.('[data-section-thumbnails]').forEach((group) => {
		const items = Array.from(group.querySelectorAll('[data-section-thumbnail-item]')) as HTMLElement[];
		items.forEach((item, index) => {
			item.dataset.thumbnailIndex = String(index);
			(item.querySelector('[data-thumbnail-number]') as HTMLElement | null)!.textContent = String(index + 1);
			(item.querySelector('[data-thumbnail-move="up"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === 0);
			(item.querySelector('[data-thumbnail-move="down"]') as HTMLButtonElement | null)?.toggleAttribute('disabled', index === items.length - 1);
		});
	});
}

function setEmptyState(editor: HTMLElement): void {
	const hasSections = Boolean(editor.querySelector('[data-page-section]'));
	(editor.querySelector('[data-section-empty-state]') as HTMLElement | null)?.classList.toggle('hidden', hasSections);
}

function selectSection(editor: HTMLElement, id: string): void {
	editor.querySelectorAll('[data-page-section]').forEach((item) => {
		const active = (item as HTMLElement).dataset.sectionId === id;
		(item as HTMLElement).dataset.active = active ? 'true' : 'false';
		item.classList.toggle('border-[var(--site-color-text)]', active);
		item.classList.toggle('shadow-sm', active);
		item.classList.toggle('border-[var(--site-color-border-soft)]', !active);
		item.setAttribute('aria-expanded', active ? 'true' : 'false');
	});
	editor.querySelectorAll('[data-section-editor-card]').forEach((card) => {
		const active = (card as HTMLElement).dataset.sectionId === id;
		(card as HTMLElement).dataset.active = active ? 'true' : 'false';
		card.classList.toggle('hidden', !active);
	});
	setEmptyState(editor);
}

export function initPageSectionsEditor(root: ParentNode | null = document): void {
	root?.querySelectorAll?.('[data-page-sections-editor]').forEach((node) => {
		const editor = node as HTMLElement;
		if (editor.dataset.initialized === 'true') return;
		editor.dataset.initialized = 'true';
		const registry = registryData(editor);
		const template = editor.dataset.sectionTemplate || '';
		const pictureFirst = editor.dataset.pictureFirst === 'true';
		const makeSection = (section: Record<string, any>) => sectionItem(section, registry, template, pictureFirst);
		const form = editor.closest('form');
		const list = editor.querySelector('[data-page-section-list]') as HTMLElement | null;
		let collections: string[] = [];
		try {
			collections = JSON.parse(editor.dataset.collectionOptions || '[]');
		} catch {
			collections = [];
		}
		let slotLayouts: Record<string, { source: string; css: string; slots: unknown[] } & LayoutGuide> = {};
		try {
			slotLayouts = JSON.parse(editor.dataset.slotLayouts || '{}');
		} catch {
			slotLayouts = {};
		}
		let pages: SitePage[] = [];
		try {
			pages = JSON.parse(editor.dataset.sitePages || '[]');
		} catch {
			pages = [];
		}
		if (pictureFirst && list) {
			const saved = JSON.parse(editor.querySelector<HTMLTextAreaElement>('#contentJson')!.value);
			list.replaceChildren(...saved.sections.map(makeSection));
		}
		const slotOptions = { pictureFirst, canEditLayouts: editor.dataset.canEditLayouts === 'true', collections, template, layouts: slotLayouts, pages };
		buildSlotEditors(editor, slotOptions);

		// Switching a slot section to another ready-made layout shows that layout's
		// fields at once, keeping the values whose slots it also has.
		editor.addEventListener('change', (event) => {
			const select = (event.target as HTMLElement | null)?.closest<HTMLSelectElement>('[data-section-layout-select]');
			const card = select?.closest<HTMLElement>('[data-section-editor-card][data-section-type="slot_section"]');
			const layout = select ? slotLayouts[select.value] : undefined;
			const mount = card?.querySelector<HTMLElement>('[data-slot-editor]');
			if (!card || !layout || !mount) return;
			const values = readSlotContent(card).values;
			const { source, css, slots } = layout;
			mount.dataset.slotContent = JSON.stringify({ source, css, slots, values });
			delete mount.dataset.slotBuilt;
			buildSlotEditors(card, slotOptions);
		});
		if (!list) return;
		restoreSections.set(editor, (sections) => {
			list.replaceChildren(...sections.map(section => {
				const slots = (!pictureFirst || sectionDraws(template, section.type, section.layout)) ? slotLayouts[section.layout]?.slots : undefined;
				return makeSection(slots ? { ...section, content: { ...section.content, slots } } : section);
			}));
			buildSlotEditors(list, slotOptions);
			updateMoveButtons(editor);
			refreshSummaries(editor);
		});

		editor.querySelector('[data-section-picker-card] [data-template-select]')?.addEventListener('change', () => updatePickerDetails(editor, slotLayouts));
		editor.querySelector('[data-section-picker-card] [data-template-all]')?.addEventListener('change', () => renderPicker(editor, slotLayouts, slotOptions.canEditLayouts));
		editor.addEventListener('input', (event) => {
			checkChangedField(event.target);
			sync(editor);
		});
		editor.addEventListener('change', (event) => {
			handleLinkKindChange(event.target as HTMLElement);
			checkChangedField(event.target);
			sync(editor);
		});
		// A photo picked from Media brings its description, unless one was written already.
		editor.addEventListener('fm:image-picked', (event) => {
			const wrapper = (event.target as HTMLElement).closest('[data-slot-kind="image"]');
			const alt = wrapper?.querySelector<HTMLInputElement>('[data-section-image-field="alt"]');
			const description = String((event as CustomEvent).detail?.alt || '');
			if (alt && !alt.value.trim() && description) alt.value = description;
			checkChangedField(alt ?? (event.target as HTMLElement));
			sync(editor);
		});
		form?.addEventListener('submit', () => sync(editor));
		bindSaveChecks(editor, form, (id) => selectSection(editor, id));

		// A new section goes below the one that is open, or at the end of the page.
		const appendSection = (section: Record<string, any>, below?: Element | null) => {
			if (pictureCapacityFull(editor) && pictureChoice(section.type, section.layout)) return;
			if (pictureFirst && !sectionDraws(template, section.type, section.layout, section.content?.values ?? section.content)) return;
			const item = makeSection(section);
			if (below) below.after(item);
			else list.appendChild(item);
			buildSlotEditors(list, slotOptions);
			(window as any).initImagePathPickers?.(list);
			updateMoveButtons(editor);
			updateThumbnailControls(editor);
			refreshSummaries(editor);
			selectSection(editor, section.id);
			sync(editor);
		};
		const orion: OrionHandlers = {
			add: appendSection,
			read: (card) => {
				const { source, css, values } = readSlotContent(card);
				return { source, css, values };
			},
			replace: (card, content) => {
				const mount = card.querySelector<HTMLElement>('[data-slot-editor]');
				if (!mount) return;
				mount.dataset.slotContent = JSON.stringify(content);
				delete mount.dataset.slotBuilt;
				buildSlotEditors(card, slotOptions);
				refreshSummaries(editor);
				sync(editor);
			},
		};

		const ask: AskHandlers = {
			add: appendSection,
			read: () => readSections(editor),
			replaceAll: (sections) => {
				list.replaceChildren(...sections.map(makeSection));
				buildSlotEditors(list, slotOptions);
				(window as any).initImagePathPickers?.(list);
				updateMoveButtons(editor);
				updateThumbnailControls(editor);
				refreshSummaries(editor);
				selectSection(editor, '');
				sync(editor);
			},
		};

		editor.addEventListener('click', (event) => {
			const target = event.target as HTMLElement | null;
			if (!target) return;
			if (target.closest('[data-add-page-section]')) {
				if (pictureFirst && editor.querySelector<HTMLSelectElement>('[data-template-select]')?.selectedOptions[0]?.disabled) return;
				const choice = pickerChoice(editor);
				const entry = choice ? registry[choice.type] : undefined;
				if (!choice || !entry) return;
				const builtin = choice.type === 'slot_section' ? slotLayouts[choice.layout] : undefined;
				const content = builtin ? { source: builtin.source, css: builtin.css, slots: builtin.slots, values: {} } : entry.defaultContent || {};
				const settings = choice.variant ? { variant: choice.variant } : {};
				appendSection({ id: sectionId(), type: choice.type, layout: choice.layout, content, settings }, list.querySelector('[data-page-section][data-active="true"]'));
				return;
			}

			const undo = target.closest<HTMLElement>('[data-section-undo]')?.closest<HTMLElement>('[data-section-removed]');
			const removed = undo ? removedSections.get(undo) : undefined;
			if (undo && removed) {
				undo.replaceWith(removed);
				updateMoveButtons(editor);
				refreshSummaries(editor);
				sync(editor);
				return;
			}

			if (handleAskClick(target, editor, ask)) return;
			if (handleOrionClick(target, editor, orion)) return;
			if (handleSlotListClick(target, editor)) return;

			const item = target.closest('[data-page-section]') as HTMLElement | null;
			if (!item) return;
			const id = item.dataset.sectionId || '';
			const thumbnailMove = target.closest('[data-thumbnail-move]') as HTMLElement | null;
			if (thumbnailMove) {
				const thumbnail = thumbnailMove.closest('[data-section-thumbnail-item]') as HTMLElement | null;
				if (!thumbnail) return;
				if (thumbnailMove.dataset.thumbnailMove === 'up') thumbnail.previousElementSibling?.before(thumbnail);
				else thumbnail.nextElementSibling?.after(thumbnail);
				updateThumbnailControls(item);
				refreshSummaries(editor);
				sync(editor);
				return;
			}
			if (target.closest('[data-section-delete]')) {
				// The open section stays open and nothing opens in its place, so the page stays where it was.
				const wasOpen = item.dataset.active === 'true';
				item.replaceWith(removedLine(item));
				updateMoveButtons(editor);
				if (wasOpen) selectSection(editor, '');
				else setEmptyState(editor);
				refreshSummaries(editor);
				sync(editor);
				return;
			}
			const move = target.closest('[data-section-move]') as HTMLElement | null;
			if (move) {
				if (move.dataset.sectionMove === 'up') item.previousElementSibling?.before(item);
				else item.nextElementSibling?.after(item);
				updateMoveButtons(editor);
				refreshSummaries(editor);
				sync(editor);
				return;
			}
			// A click inside an open section's form is for the form; one on its bar opens or closes it.
			if (target.closest('[data-section-editor-card]')) return;
			selectSection(editor, item.dataset.active === 'true' ? '' : id);
		});

		list.addEventListener('keydown', (event) => {
			if (event.key !== 'Enter' && event.key !== ' ') return;
			const target = event.target as HTMLElement | null;
			if (!target || target.closest('input, textarea, select, button, a, [contenteditable="true"]')) return;
			const item = target.closest('[data-page-section]') as HTMLElement | null;
			if (!item) return;
			if (target.closest('[data-section-editor-card]')) return;
			event.preventDefault();
			selectSection(editor, item.dataset.active === 'true' ? '' : item.dataset.sectionId || '');
		});

		initAskOrion(editor);
		renderPicker(editor, slotLayouts, slotOptions.canEditLayouts);
		updatePickerDetails(editor, slotLayouts);
		updateMoveButtons(editor);
		updateThumbnailControls(editor);
		refreshSummaries(editor);
		// Every section starts closed, so the page reads as a list.
		selectSection(editor, '');
		sync(editor);
	});
}
