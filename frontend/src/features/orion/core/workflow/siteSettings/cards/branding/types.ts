export type OrionSiteSettingsBrandingCardKey = 'branding';

export type OrionSiteSettingsBrandingDraft = {
	site_name: string;
	logo_path: string | null;
	site_name_font: string | null;
};

export type OrionSiteSettingsBrandingField = keyof OrionSiteSettingsBrandingDraft;
