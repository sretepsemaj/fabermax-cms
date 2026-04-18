import { asBoolean, asNumber, asObject, asString } from '../../../lib/normalize';

import type {
	HeaderNavSettings,
	HeaderNavFontSize,
	HeaderNavFontWeight,
	HeaderNavHeaderHeight,
	HeaderNavLayoutPreset,
	HeaderNavLinkSpacing,
} from './types';

function asLayoutPreset(value: unknown): HeaderNavLayoutPreset {
	const v = asString(value ?? '').trim();
	if (v === 'logo-left-links-right' || v === 'logo-left-cta-right' || v === 'logo-centered-links') return v;
	return 'logo-left-links-right';
}

function asFontSize(value: unknown): HeaderNavFontSize {
	const v = asString(value ?? '').trim();
	if (v === 'sm' || v === 'md' || v === 'lg' || v === 'xlg') return v;
	return 'md';
}

function asFontWeight(value: unknown): HeaderNavFontWeight {
	const v = asString(value ?? '').trim();
	if (v === 'normal' || v === 'medium' || v === 'semibold') return v;
	return 'normal';
}

function asHeaderHeight(value: unknown): HeaderNavHeaderHeight {
	const v = asString(value ?? '').trim();
	if (v === 'compact' || v === 'standard' || v === 'tall') return v;
	return 'standard';
}

function asLinkSpacing(value: unknown): HeaderNavLinkSpacing {
	const v = asString(value ?? '').trim();
	if (v === 'tight' || v === 'normal' || v === 'wide') return v;
	return 'normal';
}

function nullableString(value: unknown): string | null {
	const v = asString(value).trim();
	return v ? v : null;
}

export function normalizeHeaderNavSettings(input: unknown): HeaderNavSettings {
	const data = asObject(input);

	return {
		id: asNumber(data.id) ?? 1,
		layoutPreset: asLayoutPreset(data.layoutPreset ?? data.layout_preset),
		sticky: asBoolean(data.sticky, false),
		backgroundColor: nullableString(data.backgroundColor ?? data.background_color),
		textColor: nullableString(data.textColor ?? data.text_color),
		borderColor: nullableString(data.borderColor ?? data.border_color),
		useSiteNameFallback: asBoolean(data.useSiteNameFallback ?? data.use_site_name_fallback, true),
		navFontFamily: nullableString(data.navFontFamily ?? data.nav_font_family),
		navFontSize: asFontSize(data.navFontSize ?? data.nav_font_size),
		navFontWeight: asFontWeight(data.navFontWeight ?? data.nav_font_weight),
		brandFontSize: ((): HeaderNavFontSize | null => {
			const raw = data.brandFontSize ?? data.brand_font_size;
			if (raw === null || raw === undefined) return null;
			return asFontSize(raw);
		})(),
		headerHeight: asHeaderHeight(data.headerHeight ?? data.header_height),
		linkSpacing: asLinkSpacing(data.linkSpacing ?? data.link_spacing),
		ctaEnabled: asBoolean(data.ctaEnabled ?? data.cta_enabled, false),
		ctaLabel: nullableString(data.ctaLabel ?? data.cta_label),
		ctaHref: nullableString(data.ctaHref ?? data.cta_href),
		ctaBackgroundColor: nullableString(data.ctaBackgroundColor ?? data.cta_background_color),
		ctaTextColor: nullableString(data.ctaTextColor ?? data.cta_text_color),
		updatedAt: nullableString(data.updatedAt ?? data.updated_at) ?? undefined,
	};
}
