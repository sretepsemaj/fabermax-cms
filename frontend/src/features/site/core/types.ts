export type SiteSettings = {
	id: number;
	site_name: string;
	site_name_font?: string | null;
	logo_path: string;
	primary_font?: string | null;
	theme?: Record<string, unknown> | null;
	default_seo_title?: string | null;
	default_seo_description?: string | null;
};

export type ResolvedSiteTheme = {
	fonts: {
		body: string;
		header: string;
	};
	colors: {
		bg: string;
		panel: string;
		text: string;
		text_muted: string;
		border: string;
		border_soft: string;
		button_bg: string;
		button_bg_hover: string;
		button_text: string;
		button_text_hover: string;
	};
	layout: {
		container_width: string;
		content_width: string;
	};
	radius: {
		card: string;
		button: string;
	};
};