// Finds the display's elements on the page, and opens and scrolls to a settings card.
import type { DisplayElements } from './types';

const SITE_CONFIG_CARD_SELECTORS: Record<string, string> = {
	branding: '.site-config-branding-card',
	typography: '.site-config-typography-card',
	theme: '.site-config-theme-card',
	components: '.site-config-components-card',
	seo: '.site-config-seo-card',
};

export const SITE_CONFIG_CARD_FOCUS_OFFSET_PX = 96;

export function collectDisplayElements(root: HTMLElement): DisplayElements {
	return {
		statusEl: root.querySelector('[data-site-config-display-status]'),
		formEl: root.querySelector('form'),
		saveButton: root.querySelector('form button[type="submit"]'),
		brandingApplyButton: root.querySelector('.site-config-branding-apply button'),
		typographyApplyButton: root.querySelector('.site-config-typography-apply button'),
		themeApplyButton: root.querySelector('.site-config-theme-apply button'),
		componentsApplyButton: root.querySelector('.site-config-components-apply button'),
		siteNameInput: root.querySelector('#site_name'),
		logoPathInput: root.querySelector('#logo_path'),
		logoAltTextInput: root.querySelector('#logo_alt_text'),
		primaryFontInput: root.querySelector('#primary_font'),
		brandFontInput: root.querySelector('#brand_font'),
		navFontInput: root.querySelector('#nav_font'),
		seoTitleInput: root.querySelector('#default_seo_title'),
		seoDescriptionInput: root.querySelector('#default_seo_description'),
	};
}

export function scrollToSiteConfigCard(root: HTMLElement, cardKey: string): void {
	const selector = SITE_CONFIG_CARD_SELECTORS[cardKey];
	if (!selector) return;
	const card = root.querySelector<HTMLElement>(selector);
	if (!card) return;
	const fold = card.querySelector<HTMLDetailsElement>('details.admin-fold');
	if (fold) fold.open = true;

	const targetTop = Math.max(window.scrollY + card.getBoundingClientRect().top - SITE_CONFIG_CARD_FOCUS_OFFSET_PX, 0);
	window.scrollTo({
		top: targetTop,
		behavior: 'smooth',
	});
}
