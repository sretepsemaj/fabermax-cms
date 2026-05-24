import { normalizeIntentText } from '../shared/text';

export function isSiteSettingsIntent(text: string): boolean {
	const normalized = normalizeIntentText(text);
	return [
		'site settings',
		'what about site settings',
		'what do we need for site settings',
		'next',
		'continue',
		'step 2',
		'step two',
	].includes(normalized);
}

export function isSeoDescriptionQuestion(text: string): boolean {
	const normalized = normalizeIntentText(text);
	return (
		(normalized.includes('what is') || normalized.includes('what s') || normalized.includes('whats')) &&
		(normalized.includes('search description') || normalized.includes('seo description'))
	);
}
