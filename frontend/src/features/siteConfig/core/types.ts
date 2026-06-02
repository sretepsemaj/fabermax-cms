export type SiteThemeColors = {
	bg?: string | null;
	panel?: string | null;
	text?: string | null;
	text_muted?: string | null;
	border?: string | null;
	border_soft?: string | null;
	button_bg?: string | null;
	button_bg_hover?: string | null;
	button_text?: string | null;
	button_text_hover?: string | null;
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

export type SiteTheme = {
	preset_key?: string | null;
	primary_font?: string | null;
	colors?: SiteThemeColors | null;
	layout?: SiteThemeLayout | null;
	radius?: SiteThemeRadius | null;
};

export type SiteIdentity = {
	site_name: string;
	logo_path?: string | null;
	logo_alt_text?: string | null;
};

export type SiteBrand = {
	site_name_font?: string | null;
};

export type SiteSeoDefaults = {
	title?: string | null;
	description?: string | null;
};

export type SiteConfig = {
	id: number;
	identity: SiteIdentity;
	brand: SiteBrand;
	theme: SiteTheme;
	seo_defaults: SiteSeoDefaults;
};

export type ResolvedSiteTheme = {
	fonts: {
		body: string;
		header: string;
	};
	colors: Required<Record<keyof SiteThemeColors, string>>;
	layout: Required<Record<keyof SiteThemeLayout, string>>;
	radius: Required<Record<keyof SiteThemeRadius, string>>;
};
