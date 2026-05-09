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
	colors?: SiteThemeColors | null;
	layout?: SiteThemeLayout | null;
	radius?: SiteThemeRadius | null;
};

export type SiteSettings = {
	id: number;
	site_name: string;
	site_name_font?: string | null;
	logo_path: string;
	primary_font?: string | null;
	theme?: SiteTheme | null;
	default_seo_title?: string | null;
	default_seo_description?: string | null;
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
