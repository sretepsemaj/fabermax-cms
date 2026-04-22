import { asBoolean, asNumber, asObject, asString } from '../../../lib/normalize';

import type {
	HeaderNavBorderThickness,
	HeaderNavBrandFontSize,
	HeaderNavBrandFontWeight,
	HeaderNavBrandGap,
	HeaderNavBrandLetterSpacing,
	HeaderNavBrandLogoHeight,
	HeaderNavContentWidth,
	HeaderNavFontSize,
	HeaderNavFontWeight,
	HeaderNavHeaderHeight,
	HeaderNavLayoutPreset,
	HeaderNavLetterSpacing,
	HeaderNavLinkSpacing,
	HeaderNavSettings,
	HeaderNavTextDirection,
	HeaderNavTextTransform,
} from './types';

function nullableString(value: unknown): string | null {
	const v = asString(value).trim();
	return v ? v : null;
}

function asLayoutPreset(value: unknown): HeaderNavLayoutPreset {
	const v = asString(value).trim();
	if (
		v === 'logo-site-inline-split' ||
		v === 'logo-left-links-below-site-left' ||
		v === 'logo-site-center-links-below-center' ||
		v === 'stacked-centered'
	) {
		return v as HeaderNavLayoutPreset;
	}
	return 'logo-site-inline-split';
}

function asContentWidth(value: unknown): HeaderNavContentWidth {
	const v = asString(value).trim();
	if (v === 'site' || v === 'wide' || v === 'full') return v;
	return 'site';
}

function asTextDirection(value: unknown): HeaderNavTextDirection {
	const v = asString(value).trim();
	if (v === 'ltr' || v === 'rtl') return v;
	return 'ltr';
}

function asHeaderHeight(value: unknown): HeaderNavHeaderHeight {
	const v = asString(value).trim();
	if (v === 'compact' || v === 'standard' || v === 'tall' || v === 'xtall') return v;
	return 'standard';
}

function asBrandFontSize(value: unknown): HeaderNavBrandFontSize {
	const v = asString(value).trim();
	if (v === 'sm' || v === 'md' || v === 'lg' || v === 'xl') return v;
	return 'md';
}

function asBrandFontWeight(value: unknown): HeaderNavBrandFontWeight {
	const v = asString(value).trim();
	if (v === 'normal' || v === 'medium' || v === 'semibold' || v === 'bold') return v;
	return 'semibold';
}

function asBrandLetterSpacing(value: unknown): HeaderNavBrandLetterSpacing {
	const v = asString(value).trim();
	if (v === 'narrow' || v === 'normal' || v === 'wide') return v;
	return 'normal';
}

function asBrandGap(value: unknown): HeaderNavBrandGap {
	const v = asString(value).trim();
	if (v === 'tight' || v === 'normal' || v === 'wide') return v;
	return 'normal';
}

function asBrandLogoHeight(value: unknown): HeaderNavBrandLogoHeight {
	const v = asString(value).trim();
	if (v === 'sm' || v === 'md' || v === 'lg') return v;
	return 'md';
}

function asFontSize(value: unknown): HeaderNavFontSize {
	const v = asString(value).trim();
	if (v === 'sm' || v === 'md' || v === 'lg') return v;
	return 'md';
}

function asFontWeight(value: unknown): HeaderNavFontWeight {
	const v = asString(value).trim();
	if (v === 'normal' || v === 'medium' || v === 'semibold' || v === 'bold') return v;
	return 'normal';
}

function asTextTransform(value: unknown): HeaderNavTextTransform {
	const v = asString(value).trim();
	if (v === 'none' || v === 'uppercase') return v;
	return 'none';
}

function asLetterSpacing(value: unknown): HeaderNavLetterSpacing {
	const v = asString(value).trim();
	if (v === 'narrow' || v === 'normal' || v === 'wide') return v;
	return 'normal';
}

function asLinkSpacing(value: unknown): HeaderNavLinkSpacing {
	const v = asString(value).trim();
	if (v === 'tight' || v === 'normal' || v === 'wide') return v;
	return 'normal';
}

function asBorderThickness(value: unknown): HeaderNavBorderThickness {
	const v = asString(value).trim();
	if (v === 'none' || v === 'thin' || v === 'medium' || v === 'thick') return v;
	return 'thin';
}

export function normalizeHeaderNavSettings(input: unknown): HeaderNavSettings {
	const data = asObject(input);

	return {
		id: asNumber(data.id) ?? 1,
		layoutPreset: asLayoutPreset(data.layoutPreset ?? data.layout_preset),
		sticky: asBoolean(data.sticky, false),
		headerHeight: asHeaderHeight(data.headerHeight ?? data.header_height),
		backgroundColor: nullableString(data.backgroundColor ?? data.background_color),
		contentWidth: asContentWidth(data.contentWidth ?? data.content_width),
		textDirection: asTextDirection(data.textDirection ?? data.text_direction),

		showSiteNameWithLogo: asBoolean(
			data.showSiteNameWithLogo ?? data.show_site_name_with_logo,
			false,
		),
		brandFontSize: asBrandFontSize(data.brandFontSize ?? data.brand_font_size),
		brandFontWeight: asBrandFontWeight(data.brandFontWeight ?? data.brand_font_weight),
		brandLetterSpacing: asBrandLetterSpacing(
			data.brandLetterSpacing ?? data.brand_letter_spacing,
		),
		brandFontColor: nullableString(data.brandFontColor ?? data.brand_font_color),
		brandGap: asBrandGap(data.brandGap ?? data.brand_gap),

		brandMaxLogoHeight: asBrandLogoHeight(
			data.brandMaxLogoHeight ?? data.brand_max_logo_height,
		),

		navFontFamily: nullableString(data.navFontFamily ?? data.nav_font_family),
		navFontSize: asFontSize(data.navFontSize ?? data.nav_font_size),
		navFontWeight: asFontWeight(data.navFontWeight ?? data.nav_font_weight),
		navTextTransform: asTextTransform(data.navTextTransform ?? data.nav_text_transform),
		navLetterSpacing: asLetterSpacing(data.navLetterSpacing ?? data.nav_letter_spacing),
		linkSpacing: asLinkSpacing(data.linkSpacing ?? data.link_spacing),
		navFontColor: nullableString(data.navFontColor ?? data.nav_font_color),
		navHoverColor: nullableString(data.navHoverColor ?? data.nav_hover_color),

		showBottomBorder: asBoolean(data.showBottomBorder ?? data.show_bottom_border, true),
		borderColor: nullableString(data.borderColor ?? data.border_color),
		borderThickness: asBorderThickness(data.borderThickness ?? data.border_thickness),

		updatedAt: nullableString(data.updatedAt ?? data.updated_at) ?? undefined,
	};
}