export type OrionsiteConfigBrandingCardKey = 'branding';

export type OrionsiteConfigBrandingDraft = {
	site_name: string;
	logo_path: string | null;
	site_name_font: string | null;
};

export type OrionsiteConfigBrandingField = keyof OrionsiteConfigBrandingDraft;
