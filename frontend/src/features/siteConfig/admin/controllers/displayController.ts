import { ORION_STATE_CHANGED_EVENT, loadOrionState } from '../../../orion/core/storage';
import { getStagedSiteConfigDisplay } from '../../../orion/core/workflow/siteConfig';
import type { SiteConfig } from '../../core/types';
import { resolveSiteTheme, siteThemeStyleVars } from '../../core/theme';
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
};

function setInputValue(
	element: HTMLInputElement | HTMLTextAreaElement | null,
	value: string,
): void {
	if (!element) return;
	element.value = value;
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
		resolvedTheme: resolveSiteTheme(savedSite.theme, savedSite.theme.primary_font),
		themeMode: '',
	};

	const labels: DisplayLabels = {
		savedStatus: root.dataset.savedStatus || '',
		stagedStatus: root.dataset.stagedStatus || 'Draft changes visible here until you save the full Site Identity & Theme.',
		noLogo: root.dataset.noLogo || 'No logo yet',
		previewDescriptionFallback:
			root.dataset.previewDescriptionFallback ||
			'Global styling here also becomes the inherited default for your header and footer until later steps override it.',
		themeModeLight: root.dataset.themeModeLight || 'Light theme',
		themeModeDark: root.dataset.themeModeDark || 'Dark theme',
		themeModeDefault: root.dataset.themeModeDefault || 'Inherited site theme',
	};

	const statusEl = root.querySelector('[data-site-config-display-status]') as HTMLElement | null;
	const previewSiteNameEls = Array.from(
		root.querySelectorAll('[data-site-config-preview-site-name]'),
	) as HTMLElement[];
	const previewDescriptionEl = root.querySelector(
		'[data-site-config-preview-description]',
	) as HTMLElement | null;
	const previewLogoEl = root.querySelector('[data-site-config-preview-logo]') as HTMLElement | null;
	const previewThemeModeEl = root.querySelector(
		'[data-site-config-preview-theme-mode]',
	) as HTMLElement | null;

	const siteNameInput = root.querySelector('#site_name') as HTMLInputElement | null;
	const siteNameFontInput = root.querySelector('#site_name_font') as HTMLInputElement | null;
	const logoPathInput = root.querySelector('#logo_path') as HTMLInputElement | null;
	const primaryFontInput = root.querySelector('#primary_font') as HTMLInputElement | null;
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

		root.setAttribute(
			'style',
			siteThemeStyleVars(activeDisplay.resolvedTheme, activeDisplay.site.brand.site_name_font),
		);

		setInputValue(siteNameInput, activeDisplay.site.identity.site_name);
		setInputValue(siteNameFontInput, activeDisplay.site.brand.site_name_font ?? '');
		setInputValue(logoPathInput, activeDisplay.site.identity.logo_path ?? '');
		setInputValue(primaryFontInput, activeDisplay.site.theme.primary_font ?? '');
		setInputValue(seoTitleInput, activeDisplay.site.seo_defaults.title ?? '');
		setInputValue(seoDescriptionInput, activeDisplay.site.seo_defaults.description ?? '');

		for (const key of SITE_THEME_COLOR_KEYS) {
			const input = root.querySelector(`#theme_colors_${key}`) as HTMLInputElement | null;
			setInputValue(input, activeDisplay.resolvedTheme.colors[key] ?? '');
		}

		for (const key of SITE_THEME_LAYOUT_KEYS) {
			const input = root.querySelector(`#theme_layout_${key}`) as HTMLInputElement | null;
			setInputValue(input, activeDisplay.resolvedTheme.layout[key] ?? '');
		}

		for (const key of SITE_THEME_RADIUS_KEYS) {
			const input = root.querySelector(`#theme_radius_${key}`) as HTMLInputElement | null;
			setInputValue(input, activeDisplay.resolvedTheme.radius[key] ?? '');
		}

		for (const element of previewSiteNameEls) {
			element.textContent = activeDisplay.site.identity.site_name || 'My Site';
		}

		if (previewDescriptionEl) {
			previewDescriptionEl.textContent = previewDescription(activeDisplay.site, labels);
		}

		if (previewLogoEl) {
			previewLogoEl.textContent = activeDisplay.site.identity.logo_path?.trim()
				? `Logo: ${activeDisplay.site.identity.logo_path.trim()}`
				: labels.noLogo;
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
