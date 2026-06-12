import { DEFAULT_SITE_THEME } from '../../../../../../siteConfig/core/theme';
import type { SiteConfig, SiteThemeColors } from '../../../../../../siteConfig/core/types';
import type { OrionSiteSummary } from '../../types';
import {
	SITE_CONFIG_COMPONENTS_CARD_KEY,
	SITE_CONFIG_THEME_CARD_KEY,
	type SiteConfigCard,
} from '../types';
import type { OrionSiteConfigThemeDraft } from './types';

type ThemePalette = {
	base: string;
	hover: string;
	soft: string;
};

const COLOR_PALETTES: Record<string, ThemePalette> = {
	blue: { base: '#1d4ed8', hover: '#1e40af', soft: '#dbeafe' },
	red: { base: '#dc2626', hover: '#b91c1c', soft: '#fee2e2' },
	green: { base: '#15803d', hover: '#166534', soft: '#dcfce7' },
	yellow: { base: '#ca8a04', hover: '#a16207', soft: '#fef9c3' },
	gold: { base: '#b45309', hover: '#92400e', soft: '#fef3c7' },
	pink: { base: '#db2777', hover: '#be185d', soft: '#fce7f3' },
	purple: { base: '#7e22ce', hover: '#6b21a8', soft: '#f3e8ff' },
	orange: { base: '#ea580c', hover: '#c2410c', soft: '#ffedd5' },
	black: { base: '#111827', hover: '#030712', soft: '#e5e7eb' },
	gray: { base: '#475569', hover: '#334155', soft: '#e2e8f0' },
	grey: { base: '#475569', hover: '#334155', soft: '#e2e8f0' },
};

export function themeDraftFromSiteSummary(
	summary: OrionSiteSummary | null,
): OrionSiteConfigThemeDraft | null {
	if (!summary) return null;
	return themeDraftFromModelInput(summary.model_input);
}

export function isThemeSummary(summary: OrionSiteSummary | null): summary is OrionSiteSummary {
	return Boolean(summary?.model_input && summary.model_input.card_key === SITE_CONFIG_THEME_CARD_KEY);
}

export function themePatchFromSiteSummary(summary: OrionSiteSummary): Partial<SiteConfig> {
	const draft = themeDraftFromSiteSummary(summary);
	if (!draft) return {};

	return {
		theme: {
			colors: colorsFromThemeDraft(draft),
		},
	};
}

export const themeCard: SiteConfigCard = {
	cardKey: SITE_CONFIG_THEME_CARD_KEY,
	title: 'Theme',
	saveLabel: 'Apply theme',
	entryMessage: 'You’re on Theme. Give me one main color, an optional accent color, and whether you want a light or dark theme.',
	successMessage: [
		'Theme applied to the draft. Next, let’s set the shared component layout and corner style.',
		'',
		'This section controls page width plus card, button, and input corners.',
	].join('\n'),
	nextCardKey: SITE_CONFIG_COMPONENTS_CARD_KEY,
	draftFromSummary: themeDraftFromSiteSummary,
	isSummary: isThemeSummary,
	patchFromSummary: themePatchFromSiteSummary,
};

export function colorsFromThemeDraft(draft: OrionSiteConfigThemeDraft): SiteThemeColors {
	const mode = draft.theme_mode === 'dark' ? 'dark' : 'light';
	const primary = paletteForColor(draft.primary_color);
	const accent = draft.accent_color ? paletteForColor(draft.accent_color) : primary;

	if (mode === 'dark') {
		return {
			page: {
				bg: '#0f172a',
				panel: '#111827',
				text: '#f8fafc',
				text_muted: '#cbd5e1',
				border: accent.base,
			},
			header: {
				bg: '#020617',
				text: '#f8fafc',
				border: accent.hover,
			},
			footer: {
				bg: '#111827',
				text: '#e2e8f0',
				border: accent.base,
			},
			button: {
				bg: primary.base,
				bg_hover: primary.hover,
				text: '#ffffff',
				text_hover: '#ffffff',
			},
			bg: '#0f172a',
			panel: '#111827',
			text: '#f8fafc',
			text_muted: '#cbd5e1',
			border: accent.base,
			border_soft: accent.hover,
			button_bg: primary.base,
			button_bg_hover: primary.hover,
			button_text: '#ffffff',
			button_text_hover: '#ffffff',
		};
	}

	return {
		page: {
			bg: '#ffffff',
			panel: '#f8fafc',
			text: '#0f172a',
			text_muted: '#475569',
			border: accent.base,
		},
		header: {
			bg: '#ffffff',
			text: '#0f172a',
			border: accent.soft,
		},
		footer: {
			bg: '#e2e8f0',
			text: '#0f172a',
			border: accent.soft,
		},
		button: {
			bg: primary.base,
			bg_hover: primary.hover,
			text: '#ffffff',
			text_hover: '#ffffff',
		},
		bg: '#ffffff',
		panel: '#f8fafc',
		text: '#0f172a',
		text_muted: '#475569',
		border: accent.base,
		border_soft: accent.soft,
		button_bg: primary.base,
		button_bg_hover: primary.hover,
		button_text: '#ffffff',
		button_text_hover: '#ffffff',
	};
}

function paletteForColor(value: string): ThemePalette {
	const normalized = value.trim().toLowerCase();
	const direct = COLOR_PALETTES[normalized];
	if (direct) return direct;
	if (normalized.startsWith('#')) return { base: normalized, hover: normalized, soft: '#e2e8f0' };
	return COLOR_PALETTES.blue;
}

function themeDraftFromModelInput(value: unknown): OrionSiteConfigThemeDraft | null {
	if (!isRecord(value)) return null;
	const cardSummary = value.card_summary;
	if (!isRecord(cardSummary)) return null;

	return {
		primary_color: stringValue(cardSummary.primary_color),
		accent_color: stringValue(cardSummary.accent_color),
		theme_mode: themeModeValue(cardSummary.theme_mode),
	};
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function stringValue(value: unknown): string {
	return typeof value === 'string' ? value : '';
}

function themeModeValue(value: unknown): 'light' | 'dark' | '' {
	return value === 'light' || value === 'dark' ? value : '';
}
