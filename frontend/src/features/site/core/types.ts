export type SiteSettings = {
	id: number;
	siteName: string;
	siteNameFont?: string | null;
	logoPath: string;
	primaryFont?: string | null;
	theme?: Record<string, unknown> | null;
	defaultSeoTitle?: string | null;
	defaultSeoDescription?: string | null;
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
		textMuted: string;
		border: string;
		borderSoft: string;
		buttonBg: string;
		buttonBgHover: string;
		buttonText: string;
		buttonTextHover: string;
	};
	layout: {
		containerWidth: string;
		contentWidth: string;
	};
	radius: {
		card: string;
		button: string;
	};
};
