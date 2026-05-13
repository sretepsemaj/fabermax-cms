import type { HomeHeroSection, HomePageHeader, HomeTemplateContent, HomeTemplateSection } from './types';
import { resolveHomeTextAlignment } from '../layouts';

export const DEFAULT_HOME_HERO_SECTION: HomeHeroSection = {
	type: 'hero',
	show_card_header: true,
	heading: '',
	intro: '',
	layout_variant: 'center',
	image_path: '',
	primary_label: 'View gallery',
	primary_url: '/gallery',
	secondary_label: '',
	secondary_url: '',
};

export const DEFAULT_HOME_TEMPLATE_CONTENT: HomeTemplateContent = {
	show_page_header: true,
	page_header: {
		eyebrow: '',
		heading: '',
		intro: '',
	},
	sections: [{ ...DEFAULT_HOME_HERO_SECTION }],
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

function normalizePageHeader(value: unknown, fallback: HomePageHeader = DEFAULT_HOME_TEMPLATE_CONTENT.page_header): HomePageHeader {
	const raw = asObject(value);

	return {
		eyebrow: asString(raw.eyebrow, fallback.eyebrow),
		heading: asString(raw.heading, fallback.heading),
		intro: asString(raw.intro, fallback.intro),
	};
}

function normalizeHeroSection(value: unknown): HomeHeroSection {
	const raw = asObject(value);
	const layoutValue = raw.layout_variant ?? raw.text_alignment;

	return {
		type: 'hero',
		show_card_header: asBool(raw.show_card_header, DEFAULT_HOME_HERO_SECTION.show_card_header),
		heading: asString(raw.heading),
		intro: asString(raw.intro),
		layout_variant: resolveHomeTextAlignment(layoutValue),
		image_path: asString(raw.image_path),
		primary_label: asString(raw.primary_label, DEFAULT_HOME_HERO_SECTION.primary_label),
		primary_url: asString(raw.primary_url, DEFAULT_HOME_HERO_SECTION.primary_url),
		secondary_label: asString(raw.secondary_label),
		secondary_url: asString(raw.secondary_url),
	};
}

function normalizeSection(value: unknown): HomeTemplateSection | null {
	const raw = asObject(value);
	const type = asString(raw.type, 'hero');

	if (type === 'hero') return normalizeHeroSection(raw);
	return null;
}

export function normalizeHomeTemplateContent(value: unknown): HomeTemplateContent {
	const raw = asObject(value);
	const hasPageHeader = 'page_header' in raw;
	const rawSections = Array.isArray(raw.sections) ? raw.sections : [];
	let sections = rawSections
		.map((section) => normalizeSection(section))
		.filter((section): section is HomeTemplateSection => Boolean(section));

	if (sections.length === 0) sections = [normalizeHeroSection(raw)];

	const legacyHeaderSource = sections[0] ?? DEFAULT_HOME_HERO_SECTION;
	const pageHeader = hasPageHeader
		? normalizePageHeader(raw.page_header)
		: normalizePageHeader(
			{
				heading: raw.heading ?? legacyHeaderSource.heading,
				intro: '',
			},
			DEFAULT_HOME_TEMPLATE_CONTENT.page_header,
		);

	if (!hasPageHeader && sections.length > 0) {
		sections = [
			{
				...sections[0],
				heading: '',
			},
			...sections.slice(1),
		];
	}

	return {
		show_page_header: asBool(raw.show_page_header, DEFAULT_HOME_TEMPLATE_CONTENT.show_page_header),
		page_header: pageHeader,
		sections,
	};
}
