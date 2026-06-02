export type OrionSiteConfigBrandingCardKey = 'branding';

export type OrionSiteConfigBrandingDraft = {
	site_name: string;
	logo_path: string | null;
	site_name_font: string | null;
};

export type OrionSiteConfigBrandingField = keyof OrionSiteConfigBrandingDraft;
