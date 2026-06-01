export type OrionSiteSettingsThemeCardKey = 'theme';

export type OrionSiteSettingsThemeMode = 'light' | 'dark' | '';

export type OrionSiteSettingsThemeDraft = {
	primary_color: string;
	accent_color: string;
	theme_mode: OrionSiteSettingsThemeMode;
};

export type OrionSiteSettingsThemeField = keyof OrionSiteSettingsThemeDraft;
