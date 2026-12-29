// Builds a section's list item and its edit card.
import {
	actionFields,
	escapeHtml,
	imageFields,
	mediaLabel,
	statementFields,
	thumbnailFields,
	uploadCollection,
	uploadMediaRole,
} from './fields';
import type { RegistryEntry } from './read';
import { layoutLabel } from './summary';
import { helpTypedParagraphs } from './paragraphHelp';
import { sectionDraws } from '../../../../../designs/picture-first/draws';

function editorCard(section: Record<string, any>, registry: Record<string, RegistryEntry>, template: string, pictureFirst = false): HTMLElement {
	const entry = registry[section.type];
	const content = section.content || {};
	const image = content.image || {};
	const libraryLabel = mediaLabel(template);
	const mediaRole = uploadMediaRole(template);
	const collection = uploadCollection(template);
	const card = document.createElement('div');
	card.className = 'grid gap-4 border-t border-[var(--site-color-border-soft)] pt-4 hidden';
	card.dataset.sectionEditorCard = '';
	card.dataset.sectionId = section.id;
	card.dataset.sectionType = section.type;
	card.dataset.sectionLayout = section.layout;
	card.dataset.sectionSettings = JSON.stringify(section.settings || {});
	card.dataset.active = 'false';
	if (pictureFirst && !sectionDraws(template, section.type, section.layout, content.values ?? content)) {
		card.dataset.legacySection = JSON.stringify(section);
		card.textContent = "Picture First doesn't show this section; remove it or replace it.";
		return card;
	}
	if (section.type !== 'slot_section') card.dataset.savedContent = JSON.stringify(content);
	const options = (entry?.layouts || [{ key: section.layout, label: section.layout }])
		.filter(layout => !pictureFirst || sectionDraws(template, section.type, layout.key))
		.map((layout) => `<option value="${escapeHtml(layout.key)}" ${layout.key === section.layout ? 'selected' : ''}>${escapeHtml(layout.label)}</option>`)
		.join('');
	const header = `<div class="grid gap-2 md:grid-cols-[1fr_14rem] md:items-end"><div><div class="text-sm font-semibold">Edit ${section.type === 'slot_section' ? 'section' : escapeHtml(entry?.label || section.type)}</div><div class="text-xs text-[var(--site-color-text-muted)]">Section ID: ${escapeHtml(section.id)}</div></div><label class="grid gap-1 text-sm">${section.type === 'slot_section' ? 'Template' : 'Layout'}<select class="rounded border px-3 py-2" data-section-layout-select>${options}</select></label></div>`;
	if (section.type === 'slot_section') {
		card.innerHTML = `${header}<div class="grid gap-4" data-slot-editor data-slot-content="${escapeHtml(JSON.stringify(content))}"></div>`;
		return card;
	}
	if (section.type === 'contact_intro') {
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="contact_intro"><label class="grid gap-1 text-sm font-medium">Eyebrow<input class="rounded border px-3 py-2" data-section-field="eyebrow" value="${escapeHtml(content.eyebrow)}" /></label><label class="grid gap-1 text-sm font-medium">Heading<input class="rounded border px-3 py-2" data-section-field="heading" value="${escapeHtml(content.heading)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body">${escapeHtml(content.body)}</textarea></label></div>`;
		return card;
	}
	if (section.type === 'contact_details') {
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="contact_details"><label class="grid gap-1 text-sm font-medium">Email<input class="rounded border px-3 py-2" type="email" data-section-field="email" value="${escapeHtml(content.email)}" /></label><label class="grid gap-1 text-sm font-medium">Phone<input class="rounded border px-3 py-2" data-section-field="phone" value="${escapeHtml(content.phone)}" /></label><label class="grid gap-1 text-sm font-medium">Location<textarea class="rounded border px-3 py-2" rows="3" data-section-field="location">${escapeHtml(content.location)}</textarea></label></div>`;
		return card;
	}
	if (section.type === 'contact_form_block') {
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="contact_form_block"><label class="grid gap-1 text-sm font-medium">Heading<input class="rounded border px-3 py-2" data-section-field="heading" value="${escapeHtml(content.heading)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body">${escapeHtml(content.body)}</textarea></label><label class="grid gap-1 text-sm font-medium">Submit label<input class="rounded border px-3 py-2" data-section-field="submit_label" value="${escapeHtml(content.submit_label)}" /></label></div>`;
		return card;
	}
	if (section.type === 'rich_text') {
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="rich_text"><label class="grid gap-1 text-sm font-medium">Heading<input class="rounded border px-3 py-2" data-section-field="heading" value="${escapeHtml(content.heading)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="8" data-section-field="body">${escapeHtml(content.body)}</textarea></label></div>`;
		return card;
	}
	if (section.type === 'content_hero') {
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="content_hero"><label class="grid gap-1 text-sm font-medium">Eyebrow<input class="rounded border px-3 py-2" data-section-field="eyebrow" value="${escapeHtml(content.eyebrow)}" /></label><label class="grid gap-1 text-sm font-medium">Headline<input class="rounded border px-3 py-2" data-section-field="headline" value="${escapeHtml(content.headline)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body">${escapeHtml(content.body)}</textarea></label>${imageFields(image, libraryLabel, mediaRole, collection, section.type, true)}${actionFields('primary_action', 'Primary action', pictureFirst ? content.primary_action ?? undefined : content.primary_action)}</div>`;
		return card;
	}
	if (section.type === 'image_link_text') {
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="image_link_text"><label class="grid gap-1 text-sm font-medium">Heading<input class="rounded border px-3 py-2" data-section-field="heading" value="${escapeHtml(content.heading)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body">${escapeHtml(content.body)}</textarea></label>${imageFields(image, libraryLabel, mediaRole, collection, section.type, true)}</div>`;
		return card;
	}
	if (section.type === 'thumbnail_grid') {
		const thumbnails = Array.isArray(content.thumbnails) ? content.thumbnails as Array<Record<string, unknown>> : [];
		const thumbnailShape = ['natural', 'square', 'wide'].includes(String(content.thumbnail_shape)) ? String(content.thumbnail_shape) : 'square';
		const shapeField = `<label class="grid gap-1 text-sm font-medium">Thumbnail shape<select class="rounded border px-3 py-2" data-section-field="thumbnail_shape"><option value="natural" ${thumbnailShape === 'natural' ? 'selected' : ''}>Fit image</option><option value="square" ${thumbnailShape === 'square' ? 'selected' : ''}>Square crop</option><option value="wide" ${thumbnailShape === 'wide' ? 'selected' : ''}>Wide crop</option></select></label>`;
		card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="thumbnail_grid"><label class="grid gap-1 text-sm font-medium">Heading<input class="rounded border px-3 py-2" data-section-field="heading" value="${escapeHtml(content.heading)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="3" data-section-field="body">${escapeHtml(content.body)}</textarea></label>${shapeField}${thumbnailFields(thumbnails, libraryLabel, mediaRole, collection, section.type)}</div>`;
		return card;
	}
	card.innerHTML = `${header}<div class="grid gap-4" data-section-editor data-section-id="${escapeHtml(section.id)}" data-section-type="hero">${statementFields(content, section.layout)}<div class="grid gap-4 ${section.layout === 'hero.statement' ? 'hidden' : ''}" data-hero-standard-fields><label class="grid gap-1 text-sm font-medium">Eyebrow<input class="rounded border px-3 py-2" data-section-field="eyebrow" value="${escapeHtml(content.eyebrow)}" /></label><label class="grid gap-1 text-sm font-medium">Headline<input class="rounded border px-3 py-2" data-section-field="headline" value="${escapeHtml(content.headline)}" /></label><label class="grid gap-1 text-sm font-medium">Body<textarea class="rounded border px-3 py-2" rows="4" data-section-field="body">${escapeHtml(content.body)}</textarea></label>${imageFields(image, libraryLabel, mediaRole, collection, section.type, true)}</div><div class="grid gap-3 md:grid-cols-2">${actionFields('primary_action', 'Primary action', content.primary_action)}${actionFields('secondary_action', 'Secondary action', content.secondary_action)}</div></div>`;
	return card;
}

export function sectionItem(section: Record<string, any>, registry: Record<string, RegistryEntry>, template: string, pictureFirst = false): HTMLElement {
	const entry = registry[section.type];
	const item = document.createElement('div');
	item.className = 'grid gap-3 rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-4 text-left transition';
	item.setAttribute('role', 'button');
	item.tabIndex = 0;
	item.dataset.pageSection = '';
	item.dataset.sectionId = section.id;
	item.dataset.sectionType = section.type;
	item.dataset.sectionLayout = section.layout;
	item.dataset.active = 'false';
	item.innerHTML = `<div class="grid gap-2" data-section-summary-panel><div class="flex flex-wrap items-start justify-between gap-3"><div class="flex items-start gap-3"><img class="hidden h-12 w-12 flex-none rounded object-cover" alt="" data-section-thumb /><div><div class="text-sm font-semibold"><span class="section-arrow" aria-hidden="true">▸</span> <span data-section-number></span>. <span data-section-label>${escapeHtml(entry?.label || section.type)}</span></div><div class="text-xs text-[var(--site-color-text-muted)]" data-section-layout-label>${escapeHtml(layoutLabel(entry, section.layout))}</div></div></div><div class="flex flex-wrap gap-2"><button type="button" class="rounded border px-2 py-1 text-xs" data-section-move="up">Move up</button><button type="button" class="rounded border px-2 py-1 text-xs" data-section-move="down">Move down</button><button type="button" class="rounded border border-red-200 px-2 py-1 text-xs text-red-700" data-section-delete>Delete</button></div></div><div class="text-sm text-[var(--site-color-text-muted)]" data-section-summary>New section</div><div class="flex flex-wrap gap-2 text-xs text-[var(--site-color-text-muted)]"><span class="rounded-full border border-[var(--site-color-border-soft)] px-2 py-1" data-section-image-status>No image</span><span class="rounded-full border border-[var(--site-color-border-soft)] px-2 py-1" data-section-action-status>No link</span></div></div>`;
	const card = editorCard(section, registry, template, pictureFirst);
	item.appendChild(card);
	if (pictureFirst && !card.dataset.legacySection && section.type !== 'slot_section') {
		const fields = sectionDraws(template, section.type, section.layout, { ...section.content, image: { path: 'conditional' } }) ?? {};
		card.querySelectorAll<HTMLElement>('[data-section-field]').forEach(input => {
			if (!(input.dataset.sectionField! in fields)) input.closest('label')?.remove();
		});
		card.querySelectorAll<HTMLElement>('[data-section-action]').forEach(action => {
			if (!(action.dataset.sectionAction! in fields)) action.remove();
		});
		card.querySelectorAll('[data-section-image-link]').forEach(link => link.remove());
		card.querySelector('[data-section-image-field="shape"]')?.closest('label')?.remove();
		helpTypedParagraphs(card);
	}
	return item;
}
