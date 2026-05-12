import type { ContactTemplateContent } from './types';
import { resolveContactLayout } from './layouts';

export const DEFAULT_CONTACT_TEMPLATE_CONTENT: ContactTemplateContent = {
	heading: '',
	body: '',
	email: '',
	phone: '',
	address: '',
	layout_variant: 'stacked',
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

export function normalizeContactTemplateContent(value: unknown): ContactTemplateContent {
	const raw = asObject(value);

	return {
		heading: asString(raw.heading),
		body: asString(raw.body),
		email: asString(raw.email),
		phone: asString(raw.phone),
		address: asString(raw.address),
		layout_variant: resolveContactLayout(raw.layout_variant),
	};
}
