import type { OrionSiteSummary } from './types';
import { listValue, stringValue } from '../shared/text';

function missingSiteFieldsFor(summary: OrionSiteSummary): string[] {
	const missing: string[] = [];
	if (!summary.site_name) missing.push('site name');
	if (!summary.short_description) missing.push('short description');
	if (!summary.style_words.length) missing.push('style words');
	if (!summary.color_preferences.length) missing.push('color preferences');
	if (!summary.font_preference) missing.push('font preference');
	if (!summary.seo_description) missing.push('seo description');
	return missing;
}

function isBrandingCardSummary(summary: OrionSiteSummary): boolean {
	return summary.model_input?.card_key === 'branding';
}

export function mergeSiteSummary(previous: OrionSiteSummary | null, next: OrionSiteSummary): OrionSiteSummary {
	if (isBrandingCardSummary(next)) {
		return {
			...next,
			missing_fields: next.missing_fields,
		};
	}

	if (!previous) {
		return {
			...next,
			corner_style: stringValue((next as Record<string, unknown>).corner_style) || 'soft',
			missing_fields: missingSiteFieldsFor(next),
		};
	}

	const previousSummary = previous as Record<string, unknown>;
	const nextSummary = next as Record<string, unknown>;
	const merged: OrionSiteSummary = {
		site_name: stringValue(nextSummary.site_name) || stringValue(previousSummary.site_name),
		short_description: stringValue(nextSummary.short_description) || stringValue(previousSummary.short_description),
		logo_preference: stringValue(nextSummary.logo_preference) || stringValue(previousSummary.logo_preference),
		style_words: listValue(nextSummary.style_words),
		color_preferences: listValue(nextSummary.color_preferences),
		font_preference: stringValue(nextSummary.font_preference) || stringValue(previousSummary.font_preference),
		corner_style: stringValue(nextSummary.corner_style) || stringValue(previousSummary.corner_style) || 'soft',
		seo_title: stringValue(nextSummary.seo_title) || stringValue(previousSummary.seo_title),
		seo_description: stringValue(nextSummary.seo_description) || stringValue(previousSummary.seo_description),
		missing_fields: [],
	};

	merged.missing_fields = missingSiteFieldsFor(merged);
	return merged;
}
