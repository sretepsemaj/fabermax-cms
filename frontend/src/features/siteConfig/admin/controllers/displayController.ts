import { ORION_STATE_CHANGED_EVENT, loadOrionState } from '../../../orion/core/storage';
import { getStagedSiteConfigDisplay } from '../../../orion/core/workflow/siteConfig';
import type { SiteConfig } from '../../core/types';
import { resolveSiteTheme } from '../../core/theme';
import {
	SITE_THEME_COLOR_KEYS,
	SITE_THEME_LAYOUT_KEYS,
	SITE_THEME_RADIUS_KEYS,
} from '../forms/themeFields';

type DisplayLabels = {
	savedStatus: string;
	stagedStatus: string;
	noLogo: string;
	previewDescriptionFallback: string;
	themeModeLight: string;
	themeModeDark: string;
	themeModeDefault: string;
	yes: string;
	no: string;
	defaultValue: string;
};

function setInputValue(
	element: HTMLInputElement | HTMLTextAreaElement | null,
	value: string,
): void {
	if (!element) return;
	element.value = value;
}

function setTextValue(element: HTMLElement | null, value: string): void {
	if (!element) return;
	element.textContent = value;
}

function themeModeLabel(value: string, labels: DisplayLabels): string {
	if (value === 'dark') return labels.themeModeDark;
	if (value === 'light') return labels.themeModeLight;
	return labels.themeModeDefault;
}

function previewDescription(site: SiteConfig, labels: DisplayLabels): string {
	return (
		site.seo_defaults.description?.trim() ||
		site.seo_defaults.title?.trim() ||
		labels.previewDescriptionFallback
	);
}

function summaryValueMap(site: SiteConfig, labels: DisplayLabels): Record<string, string> {
	const fonts = site.theme.fonts ?? {};
	return {
		site_name: site.identity.site_name || 'My Site',
		logo_configured: site.identity.logo_path?.trim() ? labels.yes : labels.no,
		body_font: fonts.primary?.trim() || site.theme.primary_font?.trim() || labels.defaultValue,
		brand_font: fonts.brand?.trim() || site.brand.site_name_font?.trim() || labels.defaultValue,
		nav_font: fonts.nav?.trim() || labels.defaultValue,
		theme_configured: site.theme ? labels.yes : labels.no,
	};
}

export function initDisplayController(root: HTMLElement): void {
	if (root.dataset.siteConfigDisplayInitialized === 'true') return;
	root.dataset.siteConfigDisplayInitialized = 'true';

	const savedSiteText = root.dataset.savedSite;
	if (!savedSiteText) return;

	let savedSite: SiteConfig;
	try {
		savedSite = JSON.parse(savedSiteText) as SiteConfig;
	} catch {
		return;
	}

	const savedDisplay = {
		site: savedSite,
		resolvedTheme: resolveSiteTheme(savedSite.theme),
		themeMode: '',
	};

	const labels: DisplayLabels = {
		savedStatus: root.dataset.savedStatus || '',
		stagedStatus: root.dataset.stagedStatus || 'Draft theme visible here. Changes are not saved until you apply Site Identity & Theme.',
		noLogo: root.dataset.noLogo || 'No logo yet',
		previewDescriptionFallback:
			root.dataset.previewDescriptionFallback ||
			'Global styling here also becomes the inherited default for your header and footer until later steps override it.',
		themeModeLight: root.dataset.themeModeLight || 'Light theme',
		themeModeDark: root.dataset.themeModeDark || 'Dark theme',
		themeModeDefault: root.dataset.themeModeDefault || 'Inherited site theme',
		yes: 'Yes',
		no: 'No',
		defaultValue: 'Default',
	};

	const statusEl = root.querySelector('[data-site-config-display-status]') as HTMLElement | null;
	const previewThemeModeEl = root.querySelector(
		'[data-site-config-preview-theme-mode]',
	) as HTMLElement | null;
	const summaryValueEls = Array.from(
		root.querySelectorAll<HTMLElement>('[data-site-config-summary-value]'),
	);

	const siteNameInput = root.querySelector('#site_name') as HTMLInputElement | null;
	const logoPathInput = root.querySelector('#logo_path') as HTMLInputElement | null;
	const logoAltTextInput = root.querySelector('#logo_alt_text') as HTMLInputElement | null;
	const primaryFontInput = root.querySelector('#primary_font') as HTMLInputElement | null;
	const brandFontInput = root.querySelector('#brand_font') as HTMLInputElement | null;
	const navFontInput = root.querySelector('#nav_font') as HTMLInputElement | null;
	const seoTitleInput = root.querySelector('#default_seo_title') as HTMLInputElement | null;
	const seoDescriptionInput = root.querySelector('#default_seo_description') as HTMLTextAreaElement | null;

	const render = (): void => {
		const workflow = loadOrionState().workflowsByPath['/admin/site'] ?? null;
		const staged = getStagedSiteConfigDisplay(workflow, savedSite);
		const activeDisplay = staged?.display ?? savedDisplay;

		if (statusEl) {
			if (staged) {
				statusEl.hidden = false;
				statusEl.textContent = labels.stagedStatus;
			} else {
				statusEl.textContent = labels.savedStatus;
				statusEl.hidden = !labels.savedStatus;
			}
		}

		setInputValue(siteNameInput, activeDisplay.site.identity.site_name);
		setInputValue(logoPathInput, activeDisplay.site.identity.logo_path ?? '');
		setInputValue(logoAltTextInput, activeDisplay.site.identity.logo_alt_text ?? '');
		setInputValue(primaryFontInput, activeDisplay.site.theme.fonts?.primary ?? activeDisplay.site.theme.primary_font ?? '');
		setInputValue(brandFontInput, activeDisplay.site.theme.fonts?.brand ?? activeDisplay.site.brand.site_name_font ?? '');
		setInputValue(navFontInput, activeDisplay.site.theme.fonts?.nav ?? '');
		setInputValue(seoTitleInput, activeDisplay.site.seo_defaults.title ?? '');
		setInputValue(seoDescriptionInput, activeDisplay.site.seo_defaults.description ?? '');

		for (const key of SITE_THEME_COLOR_KEYS) {
			const input = root.querySelector(`#theme_colors_${key}`) as HTMLInputElement | null;
			switch (key) {
				case 'page_bg':
					setInputValue(input, activeDisplay.resolvedTheme.colors.page.bg);
					break;
				case 'page_panel':
					setInputValue(input, activeDisplay.resolvedTheme.colors.page.panel);
					break;
				case 'page_text':
					setInputValue(input, activeDisplay.resolvedTheme.colors.page.text);
					break;
				case 'page_text_muted':
					setInputValue(input, activeDisplay.resolvedTheme.colors.page.text_muted);
					break;
				case 'page_border':
					setInputValue(input, activeDisplay.resolvedTheme.colors.page.border);
					break;
				case 'header_bg':
					setInputValue(input, activeDisplay.resolvedTheme.colors.header.bg);
					break;
				case 'header_text':
					setInputValue(input, activeDisplay.resolvedTheme.colors.header.text);
					break;
				case 'header_border':
					setInputValue(input, activeDisplay.resolvedTheme.colors.header.border);
					break;
				case 'footer_bg':
					setInputValue(input, activeDisplay.resolvedTheme.colors.footer.bg);
					break;
				case 'footer_text':
					setInputValue(input, activeDisplay.resolvedTheme.colors.footer.text);
					break;
				case 'footer_border':
					setInputValue(input, activeDisplay.resolvedTheme.colors.footer.border);
					break;
				case 'button_bg':
					setInputValue(input, activeDisplay.resolvedTheme.colors.button.bg);
					break;
				case 'button_bg_hover':
					setInputValue(input, activeDisplay.resolvedTheme.colors.button.bg_hover);
					break;
				case 'button_text':
					setInputValue(input, activeDisplay.resolvedTheme.colors.button.text);
					break;
				case 'button_text_hover':
					setInputValue(input, activeDisplay.resolvedTheme.colors.button.text_hover);
					break;
			}
		}

		for (const key of SITE_THEME_LAYOUT_KEYS) {
			const input = root.querySelector(`#theme_layout_${key}`) as HTMLInputElement | null;
			setInputValue(input, activeDisplay.resolvedTheme.layout[key] ?? '');
		}

		for (const key of SITE_THEME_RADIUS_KEYS) {
			const input = root.querySelector(`#theme_radius_${key}`) as HTMLInputElement | null;
			setInputValue(input, activeDisplay.resolvedTheme.radius[key] ?? '');
		}

		const summaryValues = summaryValueMap(activeDisplay.site, labels);
		for (const element of summaryValueEls) {
			const key = element.dataset.siteConfigSummaryValue;
			if (!key) continue;
			setTextValue(element, summaryValues[key] ?? '');
		}

		if (previewThemeModeEl) {
			previewThemeModeEl.textContent = themeModeLabel(activeDisplay.themeMode, labels);
		}
	};

	render();
	window.addEventListener(ORION_STATE_CHANGED_EVENT, render);
	window.addEventListener('storage', render);
	window.addEventListener('focus', render);
}
