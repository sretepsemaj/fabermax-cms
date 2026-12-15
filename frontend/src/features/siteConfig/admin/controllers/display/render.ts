// Draws the display from saved settings or Orion's draft, and redraws on change.
import { ORION_STATE_CHANGED_EVENT, loadOrionState } from '../../../../orion/core/storage';
import {
	getStagedSiteConfigDisplay,
	siteConfigDisplayFromProposal,
	siteConfigDisplayFromSummary,
} from '../../../../orion/core/workflow/siteConfig';
import { siteThemeStyleVars } from '../../../core/theme';
import {
	SITE_THEME_COLOR_KEYS,
	SITE_THEME_LAYOUT_KEYS,
	SITE_THEME_RADIUS_KEYS,
	themeColorValue,
} from '../../forms/themeFields';
import { setPaletteColors } from '../../palette/card';
import { scrollToSiteConfigCard } from './elements';
import { optionalFontValue, primaryFontValue, setColorFieldValue, setInputValue } from './inputs';
import { applyThemeVars, updateBrandingPreview } from './preview';
import { isSiteConfigProposal, isSiteConfigSummary } from './summary';
import type { DisplayLabels, SiteConfigDisplayRuntime } from './types';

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
	setInputValue(root.querySelector<HTMLSelectElement>('#look'), formDisplay.site.identity.look ?? 'picture_first');
	setInputValue(root.querySelector<HTMLSelectElement>('#heading_font'), optionalFontValue(formDisplay.site.theme.fonts?.heading));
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
		setColorFieldValue(input, themeColorValue(formDisplay.resolvedTheme, key));
	}

	// Orion's draft sets page and button colors; the palette circles show them. Without a
	// draft the circles keep what the owner picked, even when the window regains focus.
	if (staged) {
		const colors = formDisplay.resolvedTheme.colors;
		setPaletteColors(root, {
			background: colors.page.bg,
			surface: colors.page.panel,
			text: colors.page.text,
			soft_text: colors.page.text_muted,
			brand: colors.button.bg,
			dark: colors.footer.bg,
		});
	}

	for (const key of SITE_THEME_LAYOUT_KEYS) {
		const input = root.querySelector(`#theme_layout_${key}`) as HTMLInputElement | null;
		setInputValue(input, formDisplay.resolvedTheme.layout[key] ?? '');
	}

	for (const key of SITE_THEME_RADIUS_KEYS) {
		const input = root.querySelector(`#theme_radius_${key}`) as HTMLInputElement | null;
		setInputValue(input, formDisplay.resolvedTheme.radius[key] ?? '');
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
