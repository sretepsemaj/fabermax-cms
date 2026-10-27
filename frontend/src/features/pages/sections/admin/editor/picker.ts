// The "add a section" picker: section type, layout and its preview.
import { escapeHtml } from './fields';
import { inputValue, registryData } from './read';

export function selectedPickerType(editor: HTMLElement): string {
	return inputValue(editor.querySelector('[data-section-type-select]')) || 'hero';
}

export function selectedPickerLayout(editor: HTMLElement): string {
	return inputValue(editor.querySelector('[data-section-picker-card] [data-section-layout-select]'));
}

export function updatePicker(editor: HTMLElement): void {
	const registry = registryData(editor);
	const entry = registry[selectedPickerType(editor)];
	const layoutSelect = editor.querySelector('[data-section-picker-card] [data-section-layout-select]') as HTMLSelectElement | null;
	if (!entry || !layoutSelect) return;
	layoutSelect.innerHTML = entry.layouts.map((layout) => `<option value="${escapeHtml(layout.key)}">${escapeHtml(layout.label)}</option>`).join('');
	layoutSelect.value = entry.defaultLayout;
	(editor.querySelector('[data-section-description]') as HTMLElement | null)!.textContent = entry.description;
	updateLayoutPreview(editor);
}

export function updateLayoutPreview(editor: HTMLElement): void {
	const registry = registryData(editor);
	const entry = registry[selectedPickerType(editor)];
	const layoutKey = selectedPickerLayout(editor);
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
