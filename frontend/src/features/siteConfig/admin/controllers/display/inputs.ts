// Fills form inputs, color fields and font values.
import { DEFAULT_SITE_FONT_KEY, resolveSiteFontKey } from '../../../core/theme';

export function setInputValue(
	element: HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement | null,
	value: string,
): void {
	if (!element) return;
	element.value = value;
}

export function setColorFieldValue(element: HTMLInputElement | null, value: string): void {
	if (!element) return;
	element.value = value;

	const wrapper = element.closest<HTMLElement>('[data-admin-color-field]');
	const picker = wrapper?.querySelector<HTMLInputElement>('[data-admin-color-picker]');
	if (picker && /^#[0-9a-fA-F]{6}$/.test(value.trim())) {
		picker.value = value.trim().toLowerCase();
	}
}

export function setTextValue(element: HTMLElement | null, value: string): void {
	if (!element) return;
	element.textContent = value;
}

export function primaryFontValue(value: string | null | undefined): string {
	return resolveSiteFontKey(value) ?? DEFAULT_SITE_FONT_KEY;
}

export function optionalFontValue(value: string | null | undefined): string {
	return resolveSiteFontKey(value) ?? '';
}
