import type { HomeTemplateContent } from './types';
import { resolveHomeTextAlignment } from './layouts';

export const DEFAULT_HOME_TEMPLATE_CONTENT: HomeTemplateContent = {
	eyebrow: '',
	heading: '',
	intro: '',
	text_alignment: 'center',
	primary_label: 'View gallery',
	primary_url: '/gallery',
	secondary_label: '',
	secondary_url: '',
};

function asObject(value: unknown): Record<string, unknown> {
	return value && typeof value === 'object' && !Array.isArray(value)
		? value as Record<string, unknown>
		: {};
}

function asString(value: unknown, fallback = ''): string {
	if (value == null) return fallback;
	return String(value).trim();
}

export function normalizeHomeTemplateContent(value: unknown): HomeTemplateContent {
	const raw = asObject(value);

	return {
		eyebrow: asString(raw.eyebrow),
		heading: asString(raw.heading),
		intro: asString(raw.intro),
		text_alignment: resolveHomeTextAlignment(raw.text_alignment),
		primary_label: asString(raw.primary_label, DEFAULT_HOME_TEMPLATE_CONTENT.primary_label),
		primary_url: asString(raw.primary_url, DEFAULT_HOME_TEMPLATE_CONTENT.primary_url),
		secondary_label: asString(raw.secondary_label),
		secondary_url: asString(raw.secondary_url),
	};
}
