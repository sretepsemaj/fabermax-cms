// The one-line summary and status chips shown on each section in the list.
import { showThumbnail } from '../../../../media/images/core/paths';
import { inputValue, matchingEditor, readContent, registryData, type RegistryEntry } from './read';
import { readSlotContent } from './slot';
import { legacySectionLabels } from '../../core/legacyLabels';

// A read-only card has the saved section, not a set of form fields to summarize.
function summaryContent(card: Element): Record<string, unknown> {
	const legacy = (card as HTMLElement).dataset.legacySection;
	return legacy ? JSON.parse(legacy).content : readContent(card);
}

function actionLabel(action: unknown): string {
	if (!action || typeof action !== 'object') return '';
	const raw = action as Record<string, unknown>;
	return raw.label && raw.href ? String(raw.label) : '';
}

function linkHref(link: unknown): string {
	if (!link || typeof link !== 'object') return '';
	const raw = link as Record<string, unknown>;
	return raw.href ? String(raw.href) : '';
}

export function layoutLabel(entry: RegistryEntry | undefined, key: string): string {
	return entry?.layouts.find((layout) => layout.key === key)?.label || key;
}

/** The image paths in a slot section's values, in order, including inside list items. */
function slotImagePaths(value: unknown): string[] {
	if (Array.isArray(value)) return value.flatMap(slotImagePaths);
	if (!value || typeof value !== 'object') return [];
	const raw = value as Record<string, unknown>;
	if (raw.source === 'path' && typeof raw.path === 'string' && raw.path) return [raw.path];
	return Object.values(raw).flatMap(slotImagePaths);
}

/** The links in a slot section's values (link slots, and images that link somewhere). */
function slotLinkCount(value: unknown): number {
	if (Array.isArray(value)) return value.reduce((sum: number, item) => sum + slotLinkCount(item), 0);
	if (!value || typeof value !== 'object') return 0;
	const raw = value as Record<string, unknown>;
	const own = typeof raw.href === 'string' && raw.href && 'target_type' in raw ? 1 : 0;
	return own + Object.values(raw).reduce((sum: number, item) => sum + slotLinkCount(item), 0);
}

function sectionSummary(card: Element): string {
	const type = (card as HTMLElement).dataset.sectionType || '';
	if (type === 'slot_section') {
		const values = (readSlotContent(card).values ?? {}) as Record<string, unknown>;
		const first = Object.values(values).find((value) => typeof value === 'string' && value.trim());
		return typeof first === 'string' ? first : 'Ready-made layout';
	}
	const content = summaryContent(card);
	if (type === 'hero' && (card as HTMLElement).dataset.sectionLayout === 'hero.statement') return String(content.quote || 'Statement section');
	if (type === 'contact_details') return String(content.email || content.phone || content.location || 'Contact details section');
	if (type === 'contact_form_block') return String(content.heading || content.body || 'Contact form block');
	if (type === 'contact_intro') return String(content.heading || content.body || 'Contact intro section');
	if (type === 'rich_text') return String(content.heading || content.body || 'Rich text section');
	if (type === 'content_hero') return String(content.headline || content.body || 'Content hero section');
	if (type === 'thumbnail_grid') {
		const thumbnails = Array.isArray(content.thumbnails) ? content.thumbnails : [];
		const count = thumbnails.filter((item) => {
			const raw = item && typeof item === 'object' ? item as Record<string, unknown> : {};
			const image = raw.image && typeof raw.image === 'object' ? raw.image as Record<string, unknown> : {};
			return Boolean(image.path);
		}).length;
		return String(content.heading || `${count || 'No'} thumbnail${count === 1 ? '' : 's'}`);
	}
	if (type === 'image_link_text') return String(content.heading || content.body || 'Image, link, and text section');
	return String(content.headline || content.body || 'Hero section');
}

function sectionImageStatus(card: Element): string {
	if ((card as HTMLElement).dataset.sectionType === 'slot_section') {
		const count = slotImagePaths(readSlotContent(card).values).length;
		return count ? `${count} photo${count === 1 ? '' : 's'}` : 'No photos';
	}
	const content = summaryContent(card);
	const thumbnails = Array.isArray(content.thumbnails) ? content.thumbnails : [];
	if (thumbnails.length) {
		const count = thumbnails.filter((item) => {
			const raw = item && typeof item === 'object' ? item as Record<string, unknown> : {};
			const image = raw.image && typeof raw.image === 'object' ? raw.image as Record<string, unknown> : {};
			return Boolean(image.path);
		}).length;
		return count ? `${count} thumbnail${count === 1 ? '' : 's'}` : 'No thumbnails';
	}
	const image = content.image as Record<string, unknown> | undefined;
	return image?.path ? 'Image set' : 'No image';
}

function sectionActionStatus(card: Element): string {
	if ((card as HTMLElement).dataset.sectionType === 'slot_section') {
		const count = slotLinkCount(readSlotContent(card).values);
		return count ? `${count} link${count === 1 ? '' : 's'}` : 'No link';
	}
	const content = summaryContent(card);
	const image = content.image && typeof content.image === 'object' ? content.image as Record<string, unknown> : {};
	const thumbnailLinks = Array.isArray(content.thumbnails) ? content.thumbnails.filter((item) => {
		const raw = item && typeof item === 'object' ? item as Record<string, unknown> : {};
		const link = raw.link && typeof raw.link === 'object' ? raw.link as Record<string, unknown> : {};
		return Boolean(link.href);
	}).length : 0;
	const labels = [actionLabel(content.primary_action), actionLabel(content.secondary_action), linkHref(image.link)].filter(Boolean);
	const count = labels.length + thumbnailLinks;
	return count ? `${count} link${count === 1 ? '' : 's'}` : 'No link';
}

export function refreshSummaries(editor: HTMLElement): void {
	const registry = registryData(editor);
	const items = Array.from(editor.querySelectorAll('[data-page-section]')) as HTMLElement[];
	items.forEach((item, index) => {
		const card = matchingEditor(editor, item.dataset.sectionId || '');
		const type = item.dataset.sectionType || card?.dataset.sectionType || '';
		const layout = inputValue(card?.querySelector('[data-section-layout-select]') || null) || item.dataset.sectionLayout || '';
		const entry = registry[type];
		item.dataset.sectionLayout = layout;
		if (card) card.dataset.sectionLayout = layout;
		item.querySelector('[data-section-number]')!.textContent = String(index + 1);
		if (item.querySelector('[data-story-toggle]')) return; // The story bar needs only its current number.
		// A ready-made section is named for its template ("Story: photo and words"), not "Ready-made layout".
		const slot = type === 'slot_section';
		item.querySelector('[data-section-label]')!.textContent = slot ? layoutLabel(entry, layout) : entry?.label || legacySectionLabels[type] || type;
		item.querySelector('[data-section-layout-label]')!.textContent = slot ? entry?.label || type : layoutLabel(entry, layout);
		const thumb = item.querySelector<HTMLImageElement>('[data-section-thumb]');
		const first = card && slot ? slotImagePaths(readSlotContent(card).values)[0] : undefined;
		if (thumb) {
			thumb.classList.toggle('hidden', !first);
			if (first && thumb.dataset.path !== first) {
				thumb.dataset.path = first;
				showThumbnail(thumb, first);
			}
		}
		if (card) {
			item.querySelector('[data-section-summary]')!.textContent = sectionSummary(card);
			item.querySelector('[data-section-image-status]')!.textContent = sectionImageStatus(card);
			item.querySelector('[data-section-action-status]')!.textContent = sectionActionStatus(card);
		}
	});
}
