// What Orion says for each settings card: entry, return, success, edit,
// reminders and switch buttons.
import type { OrionSiteConfigLabels } from '../context/labels';

export function isCardOwnedApplyCard(
	cardKey: string | null | undefined,
): boolean {
	return (
		cardKey === 'branding' ||
		cardKey === 'typography' ||
		cardKey === 'theme' ||
		cardKey === 'components' ||
		cardKey === 'seo'
	);
}

export function cardOwnedApplyReminder(
	cardKey: string | null | undefined,
	labels: OrionSiteConfigLabels,
): string {
	if (cardKey === 'seo') {
		return labels.siteConfigReminderSeo;
	}
	if (cardKey === 'components') {
		return labels.siteConfigReminderComponents;
	}
	if (cardKey === 'theme') {
		return labels.siteConfigReminderTheme;
	}
	if (cardKey === 'typography') {
		return labels.siteConfigReminderTypography;
	}
	return labels.siteConfigReminderBranding;
}

export function cardEditPrompt(
	cardKey: string | null | undefined,
	labels: OrionSiteConfigLabels,
): string {
	if (cardKey === 'branding') return labels.siteConfigEditBranding;
	if (cardKey === 'typography') return labels.siteConfigEditTypography;
	if (cardKey === 'theme') return labels.siteConfigEditTheme;
	if (cardKey === 'components') return labels.siteConfigEditComponents;
	if (cardKey === 'seo') return labels.siteConfigEditSeo;
	return labels.editReply;
}

export function cardEntryText(
	cardKey: string,
	labels: OrionSiteConfigLabels,
): string {
	if (cardKey === 'branding') return labels.siteConfigEntryBranding;
	if (cardKey === 'typography') return labels.siteConfigEntryTypography;
	if (cardKey === 'theme') return labels.siteConfigEntryTheme;
	if (cardKey === 'components') return labels.siteConfigEntryComponents;
	if (cardKey === 'seo') return labels.siteConfigEntrySeo;
	return labels.siteConfigEntryBranding;
}

export function cardReturnText(
	cardKey: string,
	labels: OrionSiteConfigLabels,
): string {
	if (cardKey === 'branding') {
		return labels.siteConfigReturnBranding;
	}
	if (cardKey === 'typography') {
		return labels.siteConfigReturnTypography;
	}
	if (cardKey === 'theme') {
		return labels.siteConfigReturnTheme;
	}
	if (cardKey === 'components') {
		return labels.siteConfigReturnComponents;
	}
	if (cardKey === 'seo') {
		return labels.siteConfigReturnSeo;
	}
	return labels.siteConfigReturnBranding;
}

export function cardSuccessText(
	cardKey: string,
	labels: OrionSiteConfigLabels,
): string {
	if (cardKey === 'branding') return labels.siteConfigSuccessBranding;
	if (cardKey === 'typography') return labels.siteConfigSuccessTypography;
	if (cardKey === 'theme') return labels.siteConfigSuccessTheme;
	if (cardKey === 'components') return labels.siteConfigSuccessComponents;
	if (cardKey === 'seo') return labels.siteConfigSuccessSeo;
	return labels.siteConfigSuccessBranding;
}

export function switchLabelForCard(
	cardKey: string,
	labels: OrionSiteConfigLabels,
): string {
	if (cardKey === 'branding') return labels.siteConfigSwitchBranding;
	if (cardKey === 'typography') return labels.siteConfigSwitchTypography;
	if (cardKey === 'theme') return labels.siteConfigSwitchTheme;
	if (cardKey === 'components') return labels.siteConfigSwitchComponents;
	if (cardKey === 'seo') return labels.siteConfigSwitchSeo;
	return labels.editSummary;
}
