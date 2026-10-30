import type { ThemeContrast, ThemeMotion, ThemeScaleChoices, ThemeSpacing, ThemeTextSize } from '../../../components/tokens/scale';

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

export type SiteThemeColors = {
	page?: SiteThemePageColors | null;
	header?: SiteThemeHeaderColors | null;
	footer?: SiteThemeFooterColors | null;
	button?: SiteThemeButtonColors | null;
};

export type SiteThemeFonts = {
	primary?: string | null;
	brand?: string | null;
	nav?: string | null;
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
};

export type SiteTheme = {
	preset_key?: string | null;
	fonts?: SiteThemeFonts | null;
	colors?: SiteThemeColors | null;
	layout?: SiteThemeLayout | null;
	radius?: SiteThemeRadius | null;
	scale?: SiteThemeScale | null;
};

/** Identity fields a client writes; the logo is chosen by media key only. */
export type SiteIdentityInput = {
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
