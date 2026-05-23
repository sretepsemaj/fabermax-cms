import { resolveContactLayout } from '../layouts';
import type {
	ContactFormSection,
	ContactIntroSection,
	ContactPageHeader,
	ContactSection,
	ContactTemplateContent,
	ContactTemplateSection,
} from './types';

export const DEFAULT_CONTACT_SECTION: ContactSection = {
	type: 'contact',
	layout_variant: 'center',
	show_card_header: false,
	email: '',
	phone: '',
	location: '',
};

export const DEFAULT_CONTACT_TEMPLATE_CONTENT: ContactTemplateContent = {
	show_page_header: true,
	page_header: {
		eyebrow: '',
		heading: 'Contact',
		intro: '',
	},
	sections: [{ ...DEFAULT_CONTACT_SECTION }],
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

function asBool(value: unknown, fallback = true): boolean {
	if (typeof value === 'boolean') return value;
	if (typeof value === 'string') {
		const normalized = value.trim().toLowerCase();
		if (normalized === 'true') return true;
		if (normalized === 'false') return false;
	}
	return fallback;
}

function normalizePageHeader(
	value: unknown,
	fallback: ContactPageHeader = DEFAULT_CONTACT_TEMPLATE_CONTENT.page_header,
): ContactPageHeader {
	const raw = asObject(value);

	return {
		eyebrow: asString(raw.eyebrow, fallback.eyebrow),
		heading: asString(raw.heading, fallback.heading),
		intro: asString(raw.intro, fallback.intro),
	};
}

function normalizeContactSection(value: unknown): ContactSection {
	const raw = asObject(value);
	const content = asObject(raw.content);
	const isBlockShape = raw.type === 'contact_details';

	return {
		type: 'contact',
		layout_variant: resolveContactLayout(isBlockShape ? raw.variant : raw.layout_variant),
		show_card_header: asBool(raw.show_card_header, DEFAULT_CONTACT_SECTION.show_card_header),
		email: asString(isBlockShape ? content.email : raw.email),
		phone: asString(isBlockShape ? content.phone : raw.phone),
		location: asString(isBlockShape ? content.location : raw.location),
	};
}

function normalizeContactIntroSection(value: unknown): ContactIntroSection {
	const raw = asObject(value);

	return {
		type: 'contact_intro',
		layout_variant: resolveContactLayout(raw.layout_variant),
		eyebrow: asString(raw.eyebrow),
		heading: asString(raw.heading),
		body: asString(raw.body),
	};
}

function normalizeContactFormSection(value: unknown): ContactFormSection {
	const raw = asObject(value);

	return {
		type: 'contact_form',
		layout_variant: resolveContactLayout(raw.layout_variant),
		heading: asString(raw.heading),
		body: asString(raw.body),
		submit_label: asString(raw.submit_label, 'Send message'),
	};
}

function normalizeContactTemplateSection(value: unknown): ContactTemplateSection {
	const raw = asObject(value);

	if (raw.type === 'contact_intro') return normalizeContactIntroSection(raw);
	if (raw.type === 'contact_form') return normalizeContactFormSection(raw);
	return normalizeContactSection(raw);
}

export function normalizeContactTemplateContent(value: unknown): ContactTemplateContent {
	const raw = asObject(value);
	const rawSections = Array.isArray(raw.sections) ? raw.sections : [];
	const sections = rawSections.map((section) => normalizeContactTemplateSection(section));

	return {
		show_page_header: asBool(raw.show_page_header, DEFAULT_CONTACT_TEMPLATE_CONTENT.show_page_header),
		page_header: normalizePageHeader(raw.page_header),
		sections: sections.length > 0 ? sections : [{ ...DEFAULT_CONTACT_SECTION }],
	};
}
