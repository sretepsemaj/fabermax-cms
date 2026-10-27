// Live preview on the page: theme colors and the site name and logo.

export function applyThemeVars(themeVars: string): void {
	const root = document.documentElement;
	for (const part of themeVars.split(';')) {
		const trimmed = part.trim();
		if (!trimmed) continue;
		const separator = trimmed.indexOf(':');
		if (separator === -1) continue;
		const key = trimmed.slice(0, separator).trim();
		const value = trimmed.slice(separator + 1).trim();
		root.style.setProperty(key, value);
	}
}

export function updateBrandingPreview(siteName: string, logoPath: string, logoAltText: string): void {
	const resolvedSiteName = siteName.trim() || 'My Site';
	for (const element of document.querySelectorAll<HTMLElement>('[data-site-brand-name]')) {
		element.textContent = resolvedSiteName;
	}

	for (const element of document.querySelectorAll<HTMLImageElement>('[data-site-brand-logo]')) {
		const nextLogoPath = logoPath.trim();
		if (!nextLogoPath) continue;
		element.src = nextLogoPath;
		element.alt = logoAltText.trim() || resolvedSiteName;
	}
}
