import type { ThemeContrast, ThemeMotion, ThemePictures, ThemeScaleChoices, ThemeSpacing, ThemeTextSize } from '../../../components/tokens/scale';

export type SiteThemePageColors = {
	bg?: string | null;
	panel?: string | null;
	text?: string | null;
	text_muted?: string | null;
	border?: string | null;
};

export type SiteThemeHeaderColors = {
	bg?: string | null;
	text?: string | null;
	border?: string | null;
	/** The line that slides under the menu tabs; empty means the menu's own word color. */
	accent?: string | null;
};

export type SiteThemeFooterColors = {
	bg?: string | null;
	text?: string | null;
	border?: string | null;
};

export type SiteThemeButtonColors = {
	bg?: string | null;
	bg_hover?: string | null;
	text?: string | null;
	text_hover?: string | null;
};

// The site's seven named colors (orion/workflows/palette-plan.md). "site_colors" means none
// is stored: the backend reads it from the page, button and footer colors.
export type PaletteSource = 'site_colors' | 'human' | 'ready' | 'orion' | 'old_site';

export type SitePaletteWorkedOut = {
	brand_hover: string;
	accent_hover: string;
	on_brand: string;
	on_accent: string;
	on_dark: string;
	border: string;
	soft_tint: string;
};

export type SiteThemePalette = {
	background?: string | null;
	surface?: string | null;
	text?: string | null;
	soft_text?: string | null;
	brand?: string | null;
	accent?: string | null;
	dark?: string | null;
	source?: PaletteSource | null;
	ready_key?: string | null;
	// Read only: worked out by the backend, never sent.
	worked_out?: SitePaletteWorkedOut | null;
};

// A hand-made palette an owner can start from (GET /admin/v1/site-config/palettes).
export type ReadyPalette = {
	key: string;
	name: string;
	mode: 'light' | 'dark';
	palette: SiteThemePalette;
};

export type SiteThemeColors = {
	page?: SiteThemePageColors | null;
	header?: SiteThemeHeaderColors | null;
	footer?: SiteThemeFooterColors | null;
	button?: SiteThemeButtonColors | null;
	palette?: SiteThemePalette | null;
};

export type SiteThemeFonts = {
	primary?: string | null;
	brand?: string | null;
	nav?: string | null;
	// Headings; without it they use the primary (body) font.
	heading?: string | null;
};

export type SiteThemeLayout = {
	container_width?: string | null;
	content_width?: string | null;
};

export type SiteThemeRadius = {
	card?: string | null;
	button?: string | null;
	input?: string | null;
};

/** Three plain choices the site's text sizes and spacing are worked out from. */
export type SiteThemeScale = {
	text_size?: ThemeTextSize | null;
	contrast?: ThemeContrast | null;
	spacing?: ThemeSpacing | null;
	motion?: ThemeMotion | null;
	pictures?: ThemePictures | null;
};

export type SiteTheme = {
	story_words_colors?: string[];
	preset_key?: string | null;
	fonts?: SiteThemeFonts | null;
	colors?: SiteThemeColors | null;
	layout?: SiteThemeLayout | null;
	radius?: SiteThemeRadius | null;
	scale?: SiteThemeScale | null;
};

/** Identity fields a client writes; the logo is chosen by media key only. */
export type SiteIdentityInput = {
	page_design?: 'classic' | 'picture_first';
	look?: 'picture_first' | 'own';
	tagline?: string | null;
	site_name: string;
	logo_media_key?: string | null;
	logo_alt_text?: string | null;
};

export type SiteIdentity = SiteIdentityInput & {
	/** Read-only: resolved by the backend from logo_media_key. */
	logo_path?: string | null;
	logo_thumb_path?: string | null;
};

export type SiteSeoDefaults = {
	title?: string | null;
	description?: string | null;
};

export type SiteConfig = {
	id: number;
	identity: SiteIdentity;
	theme: SiteTheme;
	seo_defaults: SiteSeoDefaults;
};

/** Body for PUT /admin/v1/site-config (SiteConfigReplace): no read-only fields. */
export type SiteConfigReplacePayload = Omit<SiteConfig, 'id' | 'identity'> & {
	identity: SiteIdentityInput;
};

export type ResolvedSiteTheme = {
	fonts: {
		primary: string;
		brand: string;
		nav: string;
		heading: string;
	};
	colors: {
		page: Required<Record<keyof SiteThemePageColors, string>>;
		header: Required<Record<keyof SiteThemeHeaderColors, string>>;
		footer: Required<Record<keyof SiteThemeFooterColors, string>>;
		button: Required<Record<keyof SiteThemeButtonColors, string>>;
	};
	layout: Required<Record<keyof SiteThemeLayout, string>>;
	radius: Required<Record<keyof SiteThemeRadius, string>>;
	scale: ThemeScaleChoices;
};
