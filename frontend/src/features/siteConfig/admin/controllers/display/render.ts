// Draws the display from saved settings or Orion's draft, and redraws on change.
import { ORION_STATE_CHANGED_EVENT, loadOrionState } from '../../../../orion/core/storage';
import {
	getStagedSiteConfigDisplay,
	siteConfigDisplayFromProposal,
	siteConfigDisplayFromSummary,
} from '../../../../orion/core/workflow/siteConfig';
import { siteFontLabelForValue, siteThemeStyleVars } from '../../../core/theme';
import type { SiteConfig } from '../../../core/types';
import { SITE_THEME_COLOR_KEYS, SITE_THEME_LAYOUT_KEYS, SITE_THEME_RADIUS_KEYS } from '../../forms/themeFields';
import { scrollToSiteConfigCard } from './elements';
import { optionalFontValue, primaryFontValue, setColorFieldValue, setInputValue, setTextValue } from './inputs';
import { applyThemeVars, updateBrandingPreview } from './preview';
import { isSiteConfigProposal, isSiteConfigSummary } from './summary';
import type { DisplayLabels, SiteConfigDisplayRuntime } from './types';

export function summaryValueMap(site: SiteConfig, labels: DisplayLabels): Record<string, string> {
	const fonts = site.theme.fonts ?? {};
	return {
		site_name: site.identity.site_name || 'My Site',
		logo_configured: site.identity.logo_path?.trim() ? labels.yes : labels.no,
		body_font: siteFontLabelForValue(fonts.primary?.trim(), labels.defaultValue),
		brand_font: siteFontLabelForValue(fonts.brand?.trim(), labels.defaultValue),
		nav_font: siteFontLabelForValue(fonts.nav?.trim(), labels.defaultValue),
		theme_configured: site.theme ? labels.yes : labels.no,
	};
}

export function renderDisplay(runtime: SiteConfigDisplayRuntime): void {
	const { root, savedSite, savedDisplay, labels, elements } = runtime;
	const workflow = loadOrionState().workflowsByPath['/admin/site'] ?? null;
	const staged = getStagedSiteConfigDisplay(workflow, savedSite);
	const formDisplay = staged?.display ?? savedDisplay;
	const committedDisplay =
		workflow?.domain === 'site_config' && isSiteConfigSummary(workflow.draftSummary)
			? siteConfigDisplayFromSummary(workflow.draftSummary, savedSite)
			: workflow?.domain === 'site_config' && isSiteConfigProposal(workflow.draftProposal)
				? siteConfigDisplayFromProposal(workflow.draftProposal, savedSite)
				: savedDisplay;
	applyThemeVars(siteThemeStyleVars(committedDisplay.resolvedTheme));

	if (elements.statusEl) {
		if (staged) {
			elements.statusEl.hidden = false;
			elements.statusEl.textContent =
				staged.source === 'preview_proposal' || staged.source === 'preview_summary'
					? labels.previewStatus
					: labels.stagedStatus;
		} else {
			elements.statusEl.textContent = labels.savedStatus;
			elements.statusEl.hidden = !labels.savedStatus;
		}
	}

	if (elements.saveButton) {
		elements.saveButton.disabled = false;
		elements.saveButton.classList.remove('cursor-not-allowed');
		elements.saveButton.classList.remove('opacity-60');
	}

	setInputValue(elements.siteNameInput, formDisplay.site.identity.site_name);
	setInputValue(elements.logoPathInput, formDisplay.site.identity.logo_path ?? '');
	setInputValue(elements.logoAltTextInput, formDisplay.site.identity.logo_alt_text ?? '');
	updateBrandingPreview(
		committedDisplay.site.identity.site_name,
		committedDisplay.site.identity.logo_path ?? '',
		committedDisplay.site.identity.logo_alt_text ?? '',
	);
	setInputValue(
		elements.primaryFontInput,
		primaryFontValue(formDisplay.site.theme.fonts?.primary ?? ''),
	);
	setInputValue(
		elements.brandFontInput,
		optionalFontValue(formDisplay.site.theme.fonts?.brand ?? ''),
	);
	setInputValue(elements.navFontInput, optionalFontValue(formDisplay.site.theme.fonts?.nav ?? ''));
	setInputValue(elements.seoTitleInput, formDisplay.site.seo_defaults.title ?? '');
	setInputValue(elements.seoDescriptionInput, formDisplay.site.seo_defaults.description ?? '');

	for (const key of SITE_THEME_COLOR_KEYS) {
		const input = root.querySelector(`#theme_colors_${key}`) as HTMLInputElement | null;
		switch (key) {
			case 'page_bg':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.page.bg);
				break;
			case 'page_panel':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.page.panel);
				break;
			case 'page_text':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.page.text);
				break;
			case 'page_text_muted':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.page.text_muted);
				break;
			case 'page_border':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.page.border);
				break;
			case 'header_bg':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.header.bg);
				break;
			case 'header_text':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.header.text);
				break;
			case 'header_border':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.header.border);
				break;
			case 'footer_bg':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.footer.bg);
				break;
			case 'footer_text':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.footer.text);
				break;
			case 'footer_border':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.footer.border);
				break;
			case 'button_bg':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.button.bg);
				break;
			case 'button_bg_hover':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.button.bg_hover);
				break;
			case 'button_text':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.button.text);
				break;
			case 'button_text_hover':
				setColorFieldValue(input, formDisplay.resolvedTheme.colors.button.text_hover);
				break;
		}
	}

	for (const key of SITE_THEME_LAYOUT_KEYS) {
		const input = root.querySelector(`#theme_layout_${key}`) as HTMLInputElement | null;
		setInputValue(input, formDisplay.resolvedTheme.layout[key] ?? '');
	}

	for (const key of SITE_THEME_RADIUS_KEYS) {
		const input = root.querySelector(`#theme_radius_${key}`) as HTMLInputElement | null;
		setInputValue(input, formDisplay.resolvedTheme.radius[key] ?? '');
	}

	const summaryValues = summaryValueMap(committedDisplay.site, labels);
	for (const element of elements.summaryValueEls) {
		const key = element.dataset.siteConfigSummaryValue;
		if (!key) continue;
		setTextValue(element, summaryValues[key] ?? '');
	}
}

export function bindRenderListeners(runtime: SiteConfigDisplayRuntime): void {
	const { elements, labels, savedSite, render, root } = runtime;
	window.addEventListener(ORION_STATE_CHANGED_EVENT, render);
	window.addEventListener('storage', render);
	window.addEventListener('focus', render);
	window.addEventListener('orion:site-config-focus-card', (event) => {
		const cardKey = (event as CustomEvent<{ cardKey?: string }>).detail?.cardKey;
		if (!cardKey) return;
		scrollToSiteConfigCard(root, cardKey);
	});
}
