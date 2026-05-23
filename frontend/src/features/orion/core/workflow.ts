import type { OrionSiteSummary, OrionSummary, OrionWorkflowDomain, OrionWorkflowState } from './types';

export function defaultWorkflowState(): OrionWorkflowState {
	return {
		domain: 'site_profile',
		step: 'collecting',
		summary: null,
		proposal: null,
	};
}

function normalizeIntentText(text: string): string {
	return text
		.toLowerCase()
		.replace(/[^\w\s]/g, ' ')
		.replace(/\s+/g, ' ')
		.trim();
}

export function isConfirmationIntent(text: string): boolean {
	const normalized = normalizeIntentText(text);
	if (!normalized) return false;

	return [
		'yes',
		'yes looks good',
		'yes looks great',
		'yeah looks good',
		'yeah looks great',
		'looks good',
		'looks great',
		'that looks good',
		'that looks great',
		'that is right',
		'thats right',
		'that s right',
		'correct',
		'right',
		'ok',
		'okay',
		'go ahead',
		'save it',
		'save this',
		'apply it',
	].includes(normalized);
}

export function isSiteSettingsIntent(text: string): boolean {
	const normalized = normalizeIntentText(text);
	return [
		'site settings',
		'what about site settings',
		'what do we need for site settings',
		'next',
		'continue',
		'step 2',
		'step two',
	].includes(normalized);
}

export function isSeoDescriptionQuestion(text: string): boolean {
	const normalized = normalizeIntentText(text);
	return (
		(normalized.includes('what is') || normalized.includes('what s') || normalized.includes('whats')) &&
		(normalized.includes('search description') || normalized.includes('seo description'))
	);
}

function unique(values: string[]): string[] {
	return Array.from(new Set(values.filter(Boolean)));
}

function stringValue(value: unknown): string {
	return typeof value === 'string' ? value : '';
}

function listValue(value: unknown): string[] {
	if (Array.isArray(value)) return value.filter((item): item is string => typeof item === 'string' && Boolean(item));
	if (typeof value === 'string' && value.trim()) return [value.trim()];
	return [];
}

function missingFieldsFor(summary: OrionSummary): string[] {
	const missing: string[] = [];
	if (!summary.site_type) missing.push('site type');
	if (!summary.work) missing.push('work');
	if (!summary.audience) missing.push('audience');
	if (!summary.business_type) missing.push('business type');
	if (!summary.tone.length) missing.push('tone');
	return missing;
}

export function mergeSiteProfileSummary(previous: OrionSummary | null, next: OrionSummary): OrionSummary {
	if (!previous) return next;

	const previousSummary = previous as Record<string, unknown>;
	const nextSummary = next as Record<string, unknown>;

	const merged: OrionSummary = {
		suggested_profile_key:
			stringValue(nextSummary.suggested_profile_key) || stringValue(previousSummary.suggested_profile_key),
		site_type: stringValue(nextSummary.site_type) || stringValue(previousSummary.site_type),
		business_type: stringValue(nextSummary.business_type) || stringValue(previousSummary.business_type),
		work: stringValue(nextSummary.work) || stringValue(previousSummary.work),
		audience: stringValue(nextSummary.audience) || stringValue(previousSummary.audience),
		tone: unique([...listValue(previousSummary.tone), ...listValue(nextSummary.tone)]),
		suggested_templates: listValue(nextSummary.suggested_templates).length
			? listValue(nextSummary.suggested_templates)
			: listValue(previousSummary.suggested_templates),
		suggested_default_pages: listValue(nextSummary.suggested_default_pages).length
			? listValue(nextSummary.suggested_default_pages)
			: listValue(previousSummary.suggested_default_pages),
		suggested_asset_roles: listValue(nextSummary.suggested_asset_roles).length
			? listValue(nextSummary.suggested_asset_roles)
			: listValue(previousSummary.suggested_asset_roles),
		suggested_collections: listValue(nextSummary.suggested_collections).length
			? unique([...listValue(previousSummary.suggested_collections), ...listValue(nextSummary.suggested_collections)])
			: listValue(previousSummary.suggested_collections),
		deferred_to_site_settings: listValue(nextSummary.deferred_to_site_settings).length
			? listValue(nextSummary.deferred_to_site_settings)
			: listValue(previousSummary.deferred_to_site_settings),
		missing_fields: [],
	};

	merged.missing_fields = missingFieldsFor(merged);
	return merged;
}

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

export function mergeSiteSummary(previous: OrionSiteSummary | null, next: OrionSiteSummary): OrionSiteSummary {
	if (!previous) return next;

	const previousSummary = previous as Record<string, unknown>;
	const nextSummary = next as Record<string, unknown>;
	const merged: OrionSiteSummary = {
		site_name: stringValue(nextSummary.site_name) || stringValue(previousSummary.site_name),
		short_description: stringValue(nextSummary.short_description) || stringValue(previousSummary.short_description),
		logo_preference: stringValue(nextSummary.logo_preference) || stringValue(previousSummary.logo_preference),
		style_words: unique([...listValue(previousSummary.style_words), ...listValue(nextSummary.style_words)]),
		color_preferences: unique([
			...listValue(previousSummary.color_preferences),
			...listValue(nextSummary.color_preferences),
		]),
		font_preference: stringValue(nextSummary.font_preference) || stringValue(previousSummary.font_preference),
		seo_title: stringValue(nextSummary.seo_title) || stringValue(previousSummary.seo_title),
		seo_description: stringValue(nextSummary.seo_description) || stringValue(previousSummary.seo_description),
		missing_fields: [],
	};

	merged.missing_fields = missingSiteFieldsFor(merged);
	return merged;
}

export function createWorkflowForDomain(domain: OrionWorkflowDomain): OrionWorkflowState {
	return {
		domain,
		step: 'collecting',
		summary: null,
		proposal: null,
	};
}

export function workflowDomainForPath(pathname: string): OrionWorkflowDomain {
	if (/^\/admin\/pages\/\d+\/?$/.test(pathname)) return 'contact_page';
	return 'site_profile';
}
