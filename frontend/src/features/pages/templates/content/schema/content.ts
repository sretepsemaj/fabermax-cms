import { resolveSectionLayout } from '../layouts';
import type { ContentPageHeader, ContentSection, ContentTemplateContent } from './types';

export const DEFAULT_CONTENT_SECTION: ContentSection = {
	type: 'content',
	layout_variant: 'centered',
	show_card_header: true,
	heading: '',
	intro: '',
	body: '',
	image_path: '',
	primary_label: '',
	primary_url: '',
};

export const DEFAULT_CONTENT_TEMPLATE_CONTENT: ContentTemplateContent = {
	show_page_header: true,
	page_header: {
		eyebrow: '',
		heading: '',
		intro: '',
	},
	sections: [{ ...DEFAULT_CONTENT_SECTION }],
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
	fallback: ContentPageHeader = DEFAULT_CONTENT_TEMPLATE_CONTENT.page_header,
): ContentPageHeader {
	const raw = asObject(value);

	return {
		eyebrow: asString(raw.eyebrow, fallback.eyebrow),
		heading: asString(raw.heading, fallback.heading),
		intro: asString(raw.intro, fallback.intro),
	};
}

function normalizeContentSection(value: unknown): ContentSection {
	const raw = asObject(value);

	return {
		type: 'content',
		layout_variant: resolveSectionLayout(asString(raw.layout_variant, DEFAULT_CONTENT_SECTION.layout_variant)),
		show_card_header: asBool(raw.show_card_header, DEFAULT_CONTENT_SECTION.show_card_header),
		heading: asString(raw.heading),
		intro: asString(raw.intro),
		body: asString(raw.body),
		image_path: asString(raw.image_path),
		primary_label: asString(raw.primary_label),
		primary_url: asString(raw.primary_url),
	};
}

export function normalizeContentTemplateContent(value: unknown): ContentTemplateContent {
	const raw = asObject(value);
	const rawSections = Array.isArray(raw.sections) ? raw.sections : [];
	const sections = rawSections.map((section) => normalizeContentSection(section));

	return {
		show_page_header: asBool(raw.show_page_header, DEFAULT_CONTENT_TEMPLATE_CONTENT.show_page_header),
		page_header: normalizePageHeader(raw.page_header),
		sections: sections.length > 0 ? sections : [{ ...DEFAULT_CONTENT_SECTION }],
	};
}
