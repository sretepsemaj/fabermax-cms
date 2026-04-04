export type NavItem = {
	key: string;
	enabled: boolean;
	label: string;
	href: string;
};

export type SiteSettings = {
	id: number;
	siteName: string;
	logoPath: string;
	primaryFont?: string | null;
	headingFont?: string | null;
	theme?: Record<string, unknown> | null;
	defaultSeoTitle?: string | null;
	defaultSeoDescription?: string | null;
	footerText?: string | null;
};

export type SiteConfig = SiteSettings & {
	navItems: NavItem[];
};

export type ResolvedSiteTheme = {
	fonts: {
		body: string;
		heading: string;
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
