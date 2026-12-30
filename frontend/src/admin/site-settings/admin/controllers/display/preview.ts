// Live preview of the site name and logo.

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
