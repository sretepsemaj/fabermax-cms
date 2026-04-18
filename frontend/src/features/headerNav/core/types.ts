export type HeaderNavLayoutPreset = 'logo-left-links-right' | 'logo-left-cta-right' | 'logo-centered-links';
export type HeaderNavFontSize = 'sm' | 'md' | 'lg' | 'xlg';
export type HeaderNavFontWeight = 'normal' | 'medium' | 'semibold';
export type HeaderNavHeaderHeight = 'compact' | 'standard' | 'tall';
export type HeaderNavLinkSpacing = 'tight' | 'normal' | 'wide';

export type HeaderNavSettings = {
	id: number;
	layoutPreset: HeaderNavLayoutPreset;
	sticky: boolean;
	backgroundColor?: string | null;
	textColor?: string | null;
	borderColor?: string | null;
	useSiteNameFallback: boolean;
	navFontFamily?: string | null;
	navFontSize: HeaderNavFontSize;
	navFontWeight: HeaderNavFontWeight;
	brandFontSize?: HeaderNavFontSize | null;
	headerHeight: HeaderNavHeaderHeight;
	linkSpacing: HeaderNavLinkSpacing;
	ctaEnabled: boolean;
	ctaLabel?: string | null;
	ctaHref?: string | null;
	ctaBackgroundColor?: string | null;
	ctaTextColor?: string | null;
	updatedAt?: string;
};

export interface NavItem {
	key: string;
	label: string;
	href: string;
	enabled: boolean;
}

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
