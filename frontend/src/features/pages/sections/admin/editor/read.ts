// Reads the editor's form back into page section data.
import { readSectionSettings, readSlotContent } from './slot';
import { projectSection, sectionDraws } from '../../../../../designs/picture-first/draws';

export type RegistryLayout = {
	key: string;
	label: string;
	description?: string;
};

export type RegistryEntry = {
	type: string;
	label: string;
	description: string;
	defaultLayout: string;
	layouts: RegistryLayout[];
	defaultContent: Record<string, any>;
};

export function sectionId(): string {
	return `sec_${Math.random().toString(36).slice(2, 10)}`;
}

export function inputValue(el: Element | null): string {
	if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement) {
		return el.hasAttribute('data-preserve-text') ? el.value : el.value.trim();
	}
	return '';
}

export function readAction(root: Element): Record<string, unknown> {
	const pageIdRaw = inputValue(root.querySelector('[data-section-action-field="page_id"]'));
	const pageId = pageIdRaw ? Number(pageIdRaw) : null;
	return {
		label: inputValue(root.querySelector('[data-section-action-field="label"]')),
		target_type: inputValue(root.querySelector('[data-section-action-field="target_type"]')) === 'cms_page' ? 'cms_page' : 'external_url',
		page_id: Number.isFinite(pageId) ? pageId : null,
		href: inputValue(root.querySelector('[data-section-action-field="href"]')),
	};
}

export function readContent(card: Element): Record<string, unknown> {
	const content: Record<string, unknown> = {};
	card.querySelectorAll('[data-section-field]').forEach((field) => {
		const key = (field as HTMLElement).dataset.sectionField || '';
		const value = inputValue(field);
		// Avoid adding empty statement fields to existing ordinary heroes.
		if (field.closest('[data-hero-statement-fields]') && !value && inputValue(card.querySelector('[data-section-layout-select]')) !== 'hero.statement') return;
		if (key) content[key] = value;
	});
	const imagePath = inputValue(card.querySelector('[data-section-image-field="path"]'));
	const imageAlt = inputValue(card.querySelector('[data-section-image-field="alt"]'));
	const imageShape = inputValue(card.querySelector('[data-section-image-field="shape"]'));
	if (card.querySelector('[data-section-image-field]')) {
		const image: Record<string, unknown> = { source: 'path', path: imagePath, alt: imageAlt };
		if (['natural', 'square', 'wide'].includes(imageShape)) image.shape = imageShape;
		const imageLinkRoot = card.querySelector('[data-section-image-link]');
		if (imageLinkRoot) image.link = readAction(imageLinkRoot);
		content.image = image;
	}
	if (card.querySelector('[data-section-thumbnails]')) {
		content.thumbnails = Array.from(card.querySelectorAll('[data-section-thumbnail-item]')).slice(0, 10).map((item) => {
			const imagePath = inputValue(item.querySelector('[data-image-path-input]'));
			const thumbPath = inputValue(item.querySelector('[data-image-thumb-path-input]'));
			const imageAlt = inputValue(item.querySelector('[data-thumbnail-image-field="alt"]'));
			const linkRoot = item.querySelector('[data-thumbnail-link]');
			const image: Record<string, unknown> = { source: 'path', path: imagePath, alt: imageAlt, shape: 'square' };
			if (thumbPath) image.thumb_path = thumbPath;
			return {
				image,
				link: linkRoot ? readAction(linkRoot) : { label: '', target_type: 'external_url', page_id: null, href: '' },
			};
		});
	}
	card.querySelectorAll('[data-section-action]').forEach((actionRoot) => {
		const key = (actionRoot as HTMLElement).dataset.sectionAction || '';
		if (key) content[key] = readAction(actionRoot);
	});
	return content;
}

export function readSections(editor: HTMLElement): Array<Record<string, unknown>> {
	return Array.from(editor.querySelectorAll<HTMLElement>('[data-section-editor-card]')).map((card) => {
		if (editor.dataset.pictureFirst === 'true' && card.dataset.legacySection) return JSON.parse(card.dataset.legacySection);
		const section = {
			id: card.dataset.sectionId || sectionId(),
			type: card.dataset.sectionType || 'hero',
			layout: inputValue(card.querySelector('[data-section-layout-select]')) || card.dataset.sectionLayout || 'hero.centered',
			content: card.dataset.sectionType === 'slot_section' ? readSlotContent(card) : readContent(card),
			settings: readSectionSettings(card),
		};
		if (section.type === 'slot_section') return section;
		const template = editor.dataset.sectionTemplate || '';
		const saved = JSON.parse(card.dataset.savedContent || '{}');
		const fields = sectionDraws(template, section.type, section.layout, saved) ?? {};
		const next = projectSection(template, section);
		const opaque = Object.fromEntries(Object.entries(saved).filter(([key]) => !(key in fields)));
		if (next.content.image?.path) next.content.image = { ...saved.image, ...next.content.image };
		for (const key of ['primary_action', 'secondary_action']) {
			const before = saved[key], after = next.content[key];
			if (before && after && before.href === after.href && before.label === after.label) next.content[key] = before;
		}
		return { ...next, content: { ...opaque, ...next.content } };
	});
}

export function registryData(editor: HTMLElement): Record<string, RegistryEntry> {
	return JSON.parse(editor.dataset.sectionRegistry || '{}') as Record<string, RegistryEntry>;
}

export function matchingEditor(editor: HTMLElement, id: string): HTMLElement | null {
	return editor.querySelector(`[data-section-editor-card][data-section-id="${CSS.escape(id)}"]`);
}
