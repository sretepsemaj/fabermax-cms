export type OrionsiteConfigThemeCardKey = 'theme';

export type OrionsiteConfigThemeMode = 'light' | 'dark' | '';

export type OrionsiteConfigThemeDraft = {
	primary_color: string;
	accent_color: string;
	theme_mode: OrionsiteConfigThemeMode;
};

export type OrionsiteConfigThemeField = keyof OrionsiteConfigThemeDraft;
