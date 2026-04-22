export type HeaderNavLayoutPreset =
	| 'logo-site-inline-split'
	| 'logo-left-links-below-site-left'
	| 'logo-site-center-links-below-center'
	| 'stacked-centered';

export type HeaderNavContentWidth = 'site' | 'wide' | 'full';
export type HeaderNavTextDirection = 'ltr' | 'rtl';

export type HeaderNavHeaderHeight = 'compact' | 'standard' | 'tall' | 'xtall';

export type HeaderNavBrandFontSize = 'sm' | 'md' | 'lg' | 'xl';
export type HeaderNavBrandFontWeight = 'normal' | 'medium' | 'semibold' | 'bold';
export type HeaderNavBrandLetterSpacing = 'narrow' | 'normal' | 'wide';
export type HeaderNavBrandGap = 'tight' | 'normal' | 'wide';
export type HeaderNavBrandLogoHeight = 'sm' | 'md' | 'lg';

export type HeaderNavFontSize = 'sm' | 'md' | 'lg';
export type HeaderNavFontWeight = 'normal' | 'medium' | 'semibold' | 'bold';
export type HeaderNavTextTransform = 'none' | 'uppercase';
export type HeaderNavLetterSpacing = 'narrow' | 'normal' | 'wide';
export type HeaderNavLinkSpacing = 'tight' | 'normal' | 'wide';

export type HeaderNavBorderThickness = 'none' | 'thin' | 'medium' | 'thick';

export type HeaderNavSettings = {
	id: number;
	layoutPreset: HeaderNavLayoutPreset;
	sticky: boolean;
	headerHeight: HeaderNavHeaderHeight;
	backgroundColor?: string | null;
	contentWidth: HeaderNavContentWidth;
	textDirection: HeaderNavTextDirection;

	showSiteNameWithLogo: boolean;
	brandFontSize: HeaderNavBrandFontSize;
	brandFontWeight: HeaderNavBrandFontWeight;
	brandLetterSpacing: HeaderNavBrandLetterSpacing;
	brandFontColor?: string | null;
	brandGap: HeaderNavBrandGap;
	brandMaxLogoHeight: HeaderNavBrandLogoHeight;

	navFontFamily?: string | null;
	navFontSize: HeaderNavFontSize;
	navFontWeight: HeaderNavFontWeight;
	navTextTransform: HeaderNavTextTransform;
	navLetterSpacing: HeaderNavLetterSpacing;
	linkSpacing: HeaderNavLinkSpacing;
	navFontColor?: string | null;
	navHoverColor?: string | null;

	showBottomBorder: boolean;
	borderColor?: string | null;
	borderThickness: HeaderNavBorderThickness;

	updatedAt?: string;
};

export interface NavItem {
	key: string;
	label: string;
	href: string;
	enabled: boolean;
}