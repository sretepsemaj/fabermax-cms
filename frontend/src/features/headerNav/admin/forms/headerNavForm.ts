export type HeaderNavUpdatePayload = {
	layout_preset:
		| 'logo-site-inline-split'
		| 'logo-left-links-below-site-left'
		| 'logo-site-center-links-below-center'
		| 'stacked-centered'
	sticky: boolean;
	header_height: 'compact' | 'standard' | 'tall' | 'xtall';
	background_color: string | null;
	content_width: 'site' | 'wide' | 'full';
	text_direction: 'ltr' | 'rtl';

	show_site_name_with_logo: boolean;
	brand_font_size: 'sm' | 'md' | 'lg' | 'xl';
	brand_font_weight: 'normal' | 'medium' | 'semibold' | 'bold';
	brand_letter_spacing: 'narrow' | 'normal' | 'wide';
	brand_font_color: string | null;
	brand_gap: 'tight' | 'normal' | 'wide';

	brand_max_logo_height: 'sm' | 'md' | 'lg';

	nav_font_family: string | null;
	nav_font_size: 'sm' | 'md' | 'lg';
	nav_font_weight: 'normal' | 'medium' | 'semibold' | 'bold';
	nav_text_transform: 'none' | 'uppercase';
	nav_letter_spacing: 'narrow' | 'normal' | 'wide';
	link_spacing: 'tight' | 'normal' | 'wide';
	nav_font_color: string | null;
	nav_hover_color: string | null;

	show_bottom_border: boolean;
	border_color: string | null;
	border_thickness: 'none' | 'thin' | 'medium' | 'thick';
};

function parseBool(form: FormData, name: string): boolean {
	return form.get(name) === 'true';
}

function readTrimmed(form: FormData, name: string): string {
	return String(form.get(name) || '').trim();
}

function readOptionalString(form: FormData, name: string): string | null {
	const value = readTrimmed(form, name);
	return value ? value : null;
}

function assertOneOf<T extends string>(value: string, allowed: readonly T[], label: string): T {
	if ((allowed as readonly string[]).includes(value)) return value as T;
	throw new Error(`${label} must be one of: ${allowed.join(', ')}`);
}

export function parseHeaderNavSettingsForm(form: FormData): HeaderNavUpdatePayload {
	const layoutPreset = assertOneOf(
		readTrimmed(form, 'layoutPreset'),
		[
			'logo-site-inline-split',
			'logo-left-links-below-site-left',
			'logo-site-center-links-below-center',
			'stacked-centered'
		] as const,
		'Layout preset',
	);

	const headerHeight = assertOneOf(
		readTrimmed(form, 'headerHeight'),
		['compact', 'standard', 'tall', 'xtall'] as const,
		'Header height',
	);

	const contentWidth = assertOneOf(
		readTrimmed(form, 'contentWidth'),
		['site', 'wide', 'full'] as const,
		'Content width',
	);

	const textDirection = assertOneOf(
		readTrimmed(form, 'textDirection'),
		['ltr', 'rtl'] as const,
		'Text direction',
	);

	const brandFontSize = assertOneOf(
		readTrimmed(form, 'brandFontSize'),
		['sm', 'md', 'lg', 'xl'] as const,
		'Brand font size',
	);

	const brandFontWeight = assertOneOf(
		readTrimmed(form, 'brandFontWeight'),
		['normal', 'medium', 'semibold', 'bold'] as const,
		'Brand font weight',
	);

	const brandLetterSpacing = assertOneOf(
		readTrimmed(form, 'brandLetterSpacing'),
		['narrow', 'normal', 'wide'] as const,
		'Brand letter spacing',
	);

	const brandGap = assertOneOf(
		readTrimmed(form, 'brandGap'),
		['tight', 'normal', 'wide'] as const,
		'Brand gap',
	);

	const brandMaxLogoHeight = assertOneOf(
		readTrimmed(form, 'brandMaxLogoHeight'),
		['sm', 'md', 'lg'] as const,
		'Brand max logo height',
	);

	const navFontSize = assertOneOf(
		readTrimmed(form, 'navFontSize'),
		['sm', 'md', 'lg'] as const,
		'Nav font size',
	);

	const navFontWeight = assertOneOf(
		readTrimmed(form, 'navFontWeight'),
		['normal', 'medium', 'semibold', 'bold'] as const,
		'Nav font weight',
	);

	const navTextTransform = assertOneOf(
		readTrimmed(form, 'navTextTransform'),
		['none', 'uppercase'] as const,
		'Nav text transform',
	);

	const navLetterSpacing = assertOneOf(
		readTrimmed(form, 'navLetterSpacing'),
		['narrow', 'normal', 'wide'] as const,
		'Nav letter spacing',
	);

	const linkSpacing = assertOneOf(
		readTrimmed(form, 'linkSpacing'),
		['tight', 'normal', 'wide'] as const,
		'Link spacing',
	);

	const borderThickness = assertOneOf(
		readTrimmed(form, 'borderThickness'),
		['none', 'thin', 'medium', 'thick'] as const,
		'Border thickness',
	);

	return {
		layout_preset: layoutPreset,
		sticky: parseBool(form, 'sticky'),
		header_height: headerHeight,
		background_color: readOptionalString(form, 'backgroundColor'),
		content_width: contentWidth,
		text_direction: textDirection,

		show_site_name_with_logo: parseBool(form, 'showSiteNameWithLogo'),
		brand_font_size: brandFontSize,
		brand_font_weight: brandFontWeight,
		brand_letter_spacing: brandLetterSpacing,
		brand_font_color: readOptionalString(form, 'brandFontColor'),
		brand_gap: brandGap,

		brand_max_logo_height: brandMaxLogoHeight,

		nav_font_family: readOptionalString(form, 'navFontFamily'),
		nav_font_size: navFontSize,
		nav_font_weight: navFontWeight,
		nav_text_transform: navTextTransform,
		nav_letter_spacing: navLetterSpacing,
		link_spacing: linkSpacing,
		nav_font_color: readOptionalString(form, 'navFontColor'),
		nav_hover_color: readOptionalString(form, 'navHoverColor'),

		show_bottom_border: parseBool(form, 'showBottomBorder'),
		border_color: readOptionalString(form, 'borderColor'),
		border_thickness: borderThickness,
	};
}