// Fills form inputs, color fields and font values.
import { lookFont } from '../../../../../designs/picture-first/fonts';
import { KEEP_SAVED_FONT } from '../../forms/themeFields';
const DEFAULT_SITE_FONT_KEY = 'system-sans';
const resolveSiteFontKey = (value: unknown) => lookFont(value)?.key;

export function setInputValue(
	element: HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement | null,
	value: string,
): void {
	if (!element) return;
	element.value = value;
}

export function primaryFontValue(value: string | null | undefined): string {
	return resolveSiteFontKey(value) ?? (value ? KEEP_SAVED_FONT : DEFAULT_SITE_FONT_KEY);
}

export function optionalFontValue(value: string | null | undefined): string {
	return resolveSiteFontKey(value) ?? (value ? KEEP_SAVED_FONT : '');
}
