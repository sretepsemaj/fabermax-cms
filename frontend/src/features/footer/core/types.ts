// Original keys retain their original rendering; new designs are opt-in.
export const FOOTER_LAYOUT_PRESETS = [
	'minimal', 'brand-links-copyright', 'columns', 'centered',
	'compact', 'columns_v2', 'centered_v2', 'brand_navigation', 'picture-first',
] as const;
export type FooterLayoutPreset = typeof FOOTER_LAYOUT_PRESETS[number];

export type FooterContentWidth = 'site' | 'wide' | 'full';
export type FooterTextDirection = 'ltr' | 'rtl';
export type FooterBrandLayout = 'inline' | 'stacked';
export type FooterLogoHeight = 'sm' | 'md' | 'lg';
export type FooterLinkLayout = 'inline' | 'columns' | 'stacked';
export type FooterLinkTarget = 'self' | 'blank';
export type FooterCopyrightMode = 'generated' | 'custom' | 'hidden';
export type FooterBorderThickness = 'none' | 'thin' | 'medium' | 'thick';

export type FooterCustomLink = {
	id: string;
	label: string;
	href: string;
	target: FooterLinkTarget;
};

export type FooterSocialLink = {
	id: string;
	platform: string;
	label: string;
	href: string;
};

export type FooterCopyright = {
	mode: FooterCopyrightMode;
	text: string;
};

export type FooterContent = {
	tagline: string;
	custom_links: FooterCustomLink[];
	social_links: FooterSocialLink[];
	copyright: FooterCopyright;
};

export type FooterSettings = {
	id: number;
	enabled: boolean;
	layout_preset: FooterLayoutPreset;
	content_width: FooterContentWidth;
	text_direction: FooterTextDirection;

	show_logo: boolean;
	show_site_name: boolean;
	brand_layout: FooterBrandLayout;
	logo_max_height: FooterLogoHeight;

	show_page_links: boolean;
	show_custom_links: boolean;
	link_layout: FooterLinkLayout;

	show_tagline: boolean;
	show_social_links: boolean;
	show_copyright: boolean;

	show_top_border: boolean;
	border_thickness: FooterBorderThickness;

	content: FooterContent;
	updated_at?: string;
};
