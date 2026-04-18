export type HeaderNavUpdatePayload = {
	layout_preset: 'logo-left-links-right' | 'logo-left-cta-right' | 'logo-centered-links';
	sticky: boolean;
	background_color: string | null;
	text_color: string | null;
	border_color: string | null;
	use_site_name_fallback: boolean;
	nav_font_family: string | null;
	nav_font_size: 'sm' | 'md' | 'lg' | 'xlg';
	nav_font_weight: 'normal' | 'medium' | 'semibold';
	brand_font_size: 'sm' | 'md' | 'lg' | 'xlg' | null;
	header_height: 'compact' | 'standard' | 'tall';
	link_spacing: 'tight' | 'normal' | 'wide';
	cta_enabled: boolean;
	cta_label: string | null;
	cta_href: string | null;
	cta_background_color: string | null;
	cta_text_color: string | null;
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

function readOptionalEnum<T extends string>(form: FormData, name: string, allowed: readonly T[]): T | null {
	const value = readTrimmed(form, name);
	if (!value) return null;
	return assertOneOf(value, allowed, name);
}

export function parseHeaderNavSettingsForm(form: FormData): HeaderNavUpdatePayload {
	const layoutPreset = assertOneOf(readTrimmed(form, 'layoutPreset'), [
		'logo-left-links-right',
		'logo-left-cta-right',
		'logo-centered-links',
	] as const, 'Layout preset');

	const navFontSize = assertOneOf(readTrimmed(form, 'navFontSize'), ['sm', 'md', 'lg', 'xlg'] as const, 'Nav font size');
	const brandFontSize = readOptionalEnum(form, 'brandFontSize', ['sm', 'md', 'lg', 'xlg'] as const);
	const navFontWeight = assertOneOf(
		readTrimmed(form, 'navFontWeight'),
		['normal', 'medium', 'semibold'] as const,
		'Nav font weight',
	);
	const headerHeight = assertOneOf(
		readTrimmed(form, 'headerHeight'),
		['compact', 'standard', 'tall'] as const,
		'Header height',
	);
	const linkSpacing = assertOneOf(
		readTrimmed(form, 'linkSpacing'),
		['tight', 'normal', 'wide'] as const,
		'Link spacing',
	);

	const sticky = parseBool(form, 'sticky');
	const useSiteNameFallback = parseBool(form, 'useSiteNameFallback');

	const ctaEnabled = parseBool(form, 'ctaEnabled');
	const ctaLabel = readOptionalString(form, 'ctaLabel');
	const ctaHref = readOptionalString(form, 'ctaHref');

	if (ctaEnabled && (!ctaLabel || !ctaHref)) {
		throw new Error('CTA label and href are required when CTA is enabled.');
	}

	return {
		layout_preset: layoutPreset,
		sticky,
		background_color: readOptionalString(form, 'backgroundColor'),
		text_color: readOptionalString(form, 'textColor'),
		border_color: readOptionalString(form, 'borderColor'),
		use_site_name_fallback: useSiteNameFallback,
		nav_font_family: readOptionalString(form, 'navFontFamily'),
		nav_font_size: navFontSize,
		nav_font_weight: navFontWeight,
		brand_font_size: brandFontSize,
		header_height: headerHeight,
		link_spacing: linkSpacing,
		cta_enabled: ctaEnabled,
		cta_label: ctaLabel,
		cta_href: ctaHref,
		cta_background_color: readOptionalString(form, 'ctaBackgroundColor'),
		cta_text_color: readOptionalString(form, 'ctaTextColor'),
	};
}
