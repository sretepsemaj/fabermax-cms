export type HeaderNavReplacePayload = {
	layout_preset:
		| 'logo-site-inline-split'
		| 'logo-left-links-below-site-left'
		| 'logo-site-center-links-below-center'
		| 'stacked-centered'
		| 'theme_inline_split'
		| 'brand_action'
		| 'picture-first';
	sticky: boolean;
	header_height: 'compact' | 'standard' | 'tall' | 'xtall';
	content_width: 'site' | 'wide' | 'full';
	text_direction: 'ltr' | 'rtl';

	show_site_name_with_logo: boolean;
	brand_font_size: 'sm' | 'md' | 'lg' | 'xl';
	brand_font_weight: 'normal' | 'medium' | 'semibold' | 'bold';
	brand_letter_spacing: 'narrow' | 'normal' | 'wide';
	brand_gap: 'tight' | 'normal' | 'wide';
	brand_max_logo_height: 'sm' | 'md' | 'lg' | 'xl';

	nav_font_size: 'sm' | 'md' | 'lg';
	nav_font_weight: 'normal' | 'medium' | 'semibold' | 'bold';
	nav_text_transform: 'none' | 'uppercase';
	nav_letter_spacing: 'narrow' | 'normal' | 'wide';
	link_spacing: 'tight' | 'normal' | 'wide';

	show_bottom_border: boolean;
	border_thickness: 'none' | 'thin' | 'medium' | 'thick';

	extra_link_label: string;
	extra_link_href: string;
};

function parseBool(form: FormData, name: string): boolean {
	return form.get(name) === 'true';
}

function readTrimmed(form: FormData, name: string): string {
	return String(form.get(name) || '').trim();
}

function assertOneOf<T extends string>(value: string, allowed: readonly T[], label: string): T {
	if ((allowed as readonly string[]).includes(value)) return value as T;
	throw new Error(`${label} must be one of: ${allowed.join(', ')}`);
}

export function parseHeaderNavSettingsForm(form: FormData): HeaderNavReplacePayload {
	const layout_preset = assertOneOf(
		readTrimmed(form, 'layout_preset'),
		[
			'logo-site-inline-split',
			'logo-left-links-below-site-left',
			'logo-site-center-links-below-center',
			'stacked-centered',
			'theme_inline_split',
			'brand_action',
			'picture-first',
		] as const,
		'Layout preset',
	);

	const header_height = assertOneOf(
		readTrimmed(form, 'header_height'),
		['compact', 'standard', 'tall', 'xtall'] as const,
		'Header height',
	);

	const content_width = assertOneOf(
		readTrimmed(form, 'content_width'),
		['site', 'wide', 'full'] as const,
		'Content width',
	);

	const text_direction = assertOneOf(
		readTrimmed(form, 'text_direction'),
		['ltr', 'rtl'] as const,
		'Text direction',
	);

	const brand_font_size = assertOneOf(
		readTrimmed(form, 'brand_font_size'),
		['sm', 'md', 'lg', 'xl'] as const,
		'Brand font size',
	);

	const brand_font_weight = assertOneOf(
		readTrimmed(form, 'brand_font_weight'),
		['normal', 'medium', 'semibold', 'bold'] as const,
		'Brand font weight',
	);

	const brand_letter_spacing = assertOneOf(
		readTrimmed(form, 'brand_letter_spacing'),
		['narrow', 'normal', 'wide'] as const,
		'Brand letter spacing',
	);

	const brand_gap = assertOneOf(
		readTrimmed(form, 'brand_gap'),
		['tight', 'normal', 'wide'] as const,
		'Brand gap',
	);

	const brand_max_logo_height = assertOneOf(
		readTrimmed(form, 'brand_max_logo_height'),
		['sm', 'md', 'lg', 'xl'] as const,
		'Brand max logo height',
	);

	const nav_font_size = assertOneOf(
		readTrimmed(form, 'nav_font_size'),
		['sm', 'md', 'lg'] as const,
		'Nav font size',
	);

	const nav_font_weight = assertOneOf(
		readTrimmed(form, 'nav_font_weight'),
		['normal', 'medium', 'semibold', 'bold'] as const,
		'Nav font weight',
	);

	const nav_text_transform = assertOneOf(
		readTrimmed(form, 'nav_text_transform'),
		['none', 'uppercase'] as const,
		'Nav text transform',
	);

	const nav_letter_spacing = assertOneOf(
		readTrimmed(form, 'nav_letter_spacing'),
		['narrow', 'normal', 'wide'] as const,
		'Nav letter spacing',
	);

	const link_spacing = assertOneOf(
		readTrimmed(form, 'link_spacing'),
		['tight', 'normal', 'wide'] as const,
		'Link spacing',
	);

	const border_thickness = assertOneOf(
		readTrimmed(form, 'border_thickness'),
		['none', 'thin', 'medium', 'thick'] as const,
		'Border thickness',
	);

	return {
		layout_preset,
		sticky: parseBool(form, 'sticky'),
		header_height,
		content_width,
		text_direction,

		show_site_name_with_logo: parseBool(form, 'show_site_name_with_logo'),
		brand_font_size,
		brand_font_weight,
		brand_letter_spacing,
		brand_gap,
		brand_max_logo_height,

		nav_font_size,
		nav_font_weight,
		nav_text_transform,
		nav_letter_spacing,
		link_spacing,

		show_bottom_border: parseBool(form, 'show_bottom_border'),
		border_thickness,

		// DES-HDR-3: the backend checks that both are given, or neither.
		extra_link_label: readTrimmed(form, 'extra_link_label'),
		extra_link_href: readTrimmed(form, 'extra_link_href'),
	};
}