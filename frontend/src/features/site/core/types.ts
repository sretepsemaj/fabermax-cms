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
	theme?: Record<string, unknown> | unknown[] | null;
	defaultSeoTitle?: string | null;
	defaultSeoDescription?: string | null;
	footerText?: string | null;
};

export type SiteConfig = SiteSettings & {
	navItems: NavItem[];
};
