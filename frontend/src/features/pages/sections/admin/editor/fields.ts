// HTML for a section's inputs: links, images, thumbnails, statement text.
import { HOME_STATEMENT_FIELDS } from '../../../templates/home/sections/statement';

export function escapeHtml(value: unknown): string {
	return String(value ?? '')
		.replace(/&/g, '&amp;')
		.replace(/</g, '&lt;')
		.replace(/>/g, '&gt;')
		.replace(/"/g, '&quot;');
}

export function actionFields(key: string, label: string, action: Record<string, unknown> = {}): string {
	return `<div class="grid gap-2 rounded border p-3" data-section-action="${key}"><div class="text-sm font-semibold">${label}</div><label class="grid gap-1 text-sm">Label<input class="rounded border px-3 py-2" data-section-action-field="label" value="${escapeHtml(action.label)}" /></label><label class="grid gap-1 text-sm">Target<select class="rounded border px-3 py-2" data-section-action-field="target_type"><option value="external_url" ${action.target_type !== 'cms_page' ? 'selected' : ''}>External URL</option><option value="cms_page" ${action.target_type === 'cms_page' ? 'selected' : ''}>CMS page</option></select></label><label class="grid gap-1 text-sm">CMS page ID<input class="rounded border px-3 py-2" type="number" data-section-action-field="page_id" value="${escapeHtml(action.page_id)}" /></label><label class="grid gap-1 text-sm">Href<input class="rounded border px-3 py-2" data-section-action-field="href" value="${escapeHtml(action.href)}" /></label></div>`;
}

export function mediaLabel(template: string): string {
	if (template === 'home') return 'Home media';
	if (template === 'content') return 'Content media';
	if (template === 'contact') return 'Contact media';
	return 'Page media';
}

export function uploadMediaRole(template: string): string {
	if (template === 'home') return 'home_image';
	if (template === 'content') return 'content_image';
	if (template === 'contact') return 'contact_image';
	return '';
}

export function uploadCollection(template: string): string {
	if (template === 'home') return 'home_section';
	if (template === 'content') return 'content_section';
	if (template === 'contact') return 'contact_section';
	return '';
}

/** The image picker alone: a preview, upload, choose from the library, clear. */
export function imagePickerHtml(path: string, libraryLabel = 'Page media', mediaRole = '', collection = '', category = '', presentation?: 'story'): string {
	const story = presentation === 'story';
	return `<div class="grid gap-3" data-image-path-picker data-image-picker-loading="Loading..." data-image-picker-failed-to-load="Failed to load" data-image-picker-uploading="Uploading..." data-image-picker-upload-failed="Upload failed" data-image-media-role="${escapeHtml(mediaRole)}" data-image-upload-collection="${escapeHtml(collection)}" data-image-upload-category="${escapeHtml(category)}">
			<div class="grid gap-3 ${story ? 'sm:grid-cols-[16rem_1fr]' : 'sm:grid-cols-[180px_1fr]'} sm:items-start">
				<div class="${story ? 'min-w-[13rem] max-w-[20rem] ' : ''}overflow-hidden rounded-[var(--site-radius-input)] border border-[var(--site-color-border-soft)] bg-[var(--site-color-panel)]" style="aspect-ratio: 1 / 1;" data-image-preview-wrap>
					<img class="h-full w-full ${story ? 'object-contain' : 'object-cover'} hidden"${story ? ' style="height: 100%"' : ''} alt="Selected image" loading="lazy" data-image-preview />
					<div class="h-full w-full flex items-center justify-center text-xs text-[var(--site-color-text-muted)]" data-image-preview-empty>No image selected</div>
				</div>
				<div class="grid gap-2">
					<input type="hidden" name="section-image-path" value="${escapeHtml(path)}" data-image-path-input data-section-image data-section-image-field="path" />
					<div class="flex flex-wrap items-center gap-2">
						<input class="hidden" type="file" accept="image/jpeg,image/png,image/webp" data-image-file-input />
						<button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-[var(--site-color-button-bg)] px-3 py-2 text-sm text-[var(--site-color-button-text)]" type="button" ${story ? 'data-image-choose>Choose' : 'data-image-upload>Upload image'}</button>
						<button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-white px-3 py-2 text-sm text-[var(--site-color-text)]" type="button" ${story ? 'data-image-upload>Change' : 'data-image-choose>Choose existing'}</button>
						<button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-white px-3 py-2 text-sm text-[var(--site-color-text)]" type="button" data-image-clear>${story ? 'Remove' : 'Clear'}</button>
						<div class="text-xs text-[var(--site-color-text-muted)]" data-image-status></div>
					</div>
				</div>
			</div>
			<div class="hidden" data-image-library>
				<div class="mt-2 flex flex-col gap-3 overflow-hidden rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-3">
					<div class="flex items-center justify-between gap-2">
						<div class="text-sm font-medium text-[var(--site-color-text)]">${escapeHtml(libraryLabel)}</div>
						<button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-white px-2 py-1 text-xs text-[var(--site-color-text)]" type="button" data-image-library-close>Close</button>
					</div>
					<div class="grid max-h-[32rem] gap-3 overflow-y-auto pb-1 pr-1 sm:grid-cols-2 lg:grid-cols-3" data-image-library-grid></div>
				</div>
			</div>
		</div>`;
}

export function imageFields(image: Record<string, unknown> = {}, libraryLabel = 'Page media', mediaRole = '', collection = '', category = '', includeShape = false, forSlot = false, noLink = false, presentation?: 'story'): string {
	const link = image.link && typeof image.link === 'object' ? image.link as Record<string, unknown> : {};
	const shape = ['natural', 'square', 'wide'].includes(String(image.shape)) ? String(image.shape) : 'natural';
	const shapeField = includeShape ? `<label class="grid gap-1 text-sm">Image shape<select class="rounded border px-3 py-2" data-section-image-field="shape"><option value="natural" ${shape === 'natural' ? 'selected' : ''}>Natural image shape</option><option value="square" ${shape === 'square' ? 'selected' : ''}>Square crop</option><option value="wide" ${shape === 'wide' ? 'selected' : ''}>Wide crop</option></select></label>` : '';
	return `<div class="grid gap-2 rounded border p-3">
		${presentation === 'story' ? '' : '<div class="text-sm font-semibold">Image</div>'}
		${imagePickerHtml(String(image.path ?? ''), libraryLabel, mediaRole, collection, category, presentation)}
		<label class="grid gap-1 text-sm">${forSlot ? 'Description: what the photo shows, for people who cannot see it (filled in from Media when you pick a photo)' : 'Alt text'}<input class="rounded border px-3 py-2" data-section-image-field="alt" value="${escapeHtml(image.alt)}" /></label>
		${shapeField}
		${noLink ? '' : `${forSlot ? '<details class="text-sm"><summary class="cursor-pointer">Make the photo a link (optional)</summary>' : ''}
		<div class="grid gap-2 rounded border border-[var(--site-color-border-soft)] p-3" data-section-image-link>
			<div class="text-sm font-semibold">Image click target</div>
			<label class="grid gap-1 text-sm">Target<select class="rounded border px-3 py-2" data-section-action-field="target_type"><option value="external_url" ${link.target_type !== 'cms_page' ? 'selected' : ''}>External URL</option><option value="cms_page" ${link.target_type === 'cms_page' ? 'selected' : ''}>CMS page</option></select></label>
			<label class="grid gap-1 text-sm">CMS page ID<input class="rounded border px-3 py-2" type="number" data-section-action-field="page_id" value="${escapeHtml(link.page_id)}" /></label>
			<label class="grid gap-1 text-sm">Href<input class="rounded border px-3 py-2" data-section-action-field="href" value="${escapeHtml(link.href)}" placeholder="/gallery" /></label>
		</div>
		${forSlot ? '</details>' : ''}`}
	</div>`;
}

export function thumbnailFields(thumbnails: Array<Record<string, unknown>> = [], libraryLabel = 'Page media', mediaRole = '', collection = '', category = ''): string {
	const items = Array.from({ length: 10 }, (_, index) => {
		const item = thumbnails[index] && typeof thumbnails[index] === 'object' ? thumbnails[index] as Record<string, unknown> : {};
		const image = item.image && typeof item.image === 'object' ? item.image as Record<string, unknown> : {};
		const link = item.link && typeof item.link === 'object' ? item.link as Record<string, unknown> : {};
		return `<div class="grid gap-3 rounded border border-[var(--site-color-border-soft)] p-3" data-section-thumbnail-item data-thumbnail-index="${index}">
			<div class="flex flex-wrap items-center justify-between gap-2"><div class="text-sm font-semibold">Thumbnail <span data-thumbnail-number>${index + 1}</span></div><div class="flex flex-wrap gap-2"><button class="rounded border px-2 py-1 text-xs" type="button" data-thumbnail-move="up">Move up</button><button class="rounded border px-2 py-1 text-xs" type="button" data-thumbnail-move="down">Move down</button></div></div>
			<div class="grid gap-3" data-image-path-picker data-image-picker-loading="Loading..." data-image-picker-failed-to-load="Failed to load" data-image-picker-uploading="Uploading..." data-image-picker-upload-failed="Upload failed" data-image-media-role="${escapeHtml(mediaRole)}" data-image-upload-collection="${escapeHtml(collection)}" data-image-upload-category="${escapeHtml(category)}">
				<div class="grid gap-3 sm:grid-cols-[180px_1fr] sm:items-start">
					<div class="overflow-hidden rounded-[var(--site-radius-input)] border border-[var(--site-color-border-soft)] bg-[var(--site-color-panel)]" style="aspect-ratio: 1 / 1;" data-image-preview-wrap><img class="h-full w-full object-cover hidden" alt="Selected image" loading="lazy" data-image-preview /><div class="h-full w-full flex items-center justify-center text-xs text-[var(--site-color-text-muted)]" data-image-preview-empty>No image selected</div></div>
					<div class="grid gap-2"><input type="hidden" name="section-thumbnail-${index}-path" value="${escapeHtml(image.path)}" data-image-path-input /><input type="hidden" name="section-thumbnail-${index}-thumb-path" value="${escapeHtml(image.thumb_path)}" data-image-thumb-path-input /><div class="flex flex-wrap items-center gap-2"><input class="hidden" type="file" accept="image/jpeg,image/png,image/webp" data-image-file-input /><button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-[var(--site-color-button-bg)] px-3 py-2 text-sm text-[var(--site-color-button-text)]" type="button" data-image-upload>Upload image</button><button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-white px-3 py-2 text-sm text-[var(--site-color-text)]" type="button" data-image-choose>Choose existing</button><button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-white px-3 py-2 text-sm text-[var(--site-color-text)]" type="button" data-image-clear>Clear</button><div class="text-xs text-[var(--site-color-text-muted)]" data-image-status></div></div></div>
				</div>
				<div class="hidden" data-image-library><div class="mt-2 flex flex-col gap-3 overflow-hidden rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-3"><div class="flex items-center justify-between gap-2"><div class="text-sm font-medium text-[var(--site-color-text)]">${escapeHtml(libraryLabel)}</div><button class="rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] bg-white px-2 py-1 text-xs text-[var(--site-color-text)]" type="button" data-image-library-close>Close</button></div><div class="grid max-h-[32rem] gap-3 overflow-y-auto pb-1 pr-1 sm:grid-cols-2 lg:grid-cols-3" data-image-library-grid></div></div></div>
			</div>
			<label class="grid gap-1 text-sm">Alt text<input class="rounded border px-3 py-2" data-thumbnail-image-field="alt" value="${escapeHtml(image.alt)}" /></label>
			<div class="grid gap-2 rounded border border-[var(--site-color-border-soft)] p-3" data-thumbnail-link>
				<div class="text-sm font-semibold">Thumbnail link</div>
				<label class="grid gap-1 text-sm">Target<select class="rounded border px-3 py-2" data-section-action-field="target_type"><option value="external_url" ${link.target_type !== 'cms_page' ? 'selected' : ''}>External URL</option><option value="cms_page" ${link.target_type === 'cms_page' ? 'selected' : ''}>CMS page</option></select></label>
				<label class="grid gap-1 text-sm">CMS page ID<input class="rounded border px-3 py-2" type="number" data-section-action-field="page_id" value="${escapeHtml(link.page_id)}" /></label>
				<label class="grid gap-1 text-sm">Href<input class="rounded border px-3 py-2" data-section-action-field="href" value="${escapeHtml(link.href)}" placeholder="/gallery" /></label>
			</div>
		</div>`;
	}).join('');
	return `<div class="grid gap-3 rounded border p-3" data-section-thumbnails><div><div class="text-sm font-semibold">Thumbnails</div><p class="text-xs text-[var(--site-color-text-muted)]">Add up to ten linked thumbnails. Empty thumbnail slots will not render publicly.</p></div>${items}</div>`;
}

export function statementFields(content: Record<string, unknown>, layout: string): string {
	return `<div class="grid gap-4 ${layout === 'hero.statement' ? '' : 'hidden'}" data-hero-statement-fields>${HOME_STATEMENT_FIELDS.map((field) => `<label class="grid gap-1 text-sm font-medium">${field.label}<textarea class="rounded border px-3 py-2" rows="${field.rows}" data-section-field="${field.key}" data-preserve-text>${escapeHtml(content[field.key])}</textarea></label>`).join('')}</div>`;
}
