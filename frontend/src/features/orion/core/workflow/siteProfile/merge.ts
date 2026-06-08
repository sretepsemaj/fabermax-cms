import type { OrionSummary } from './types';
import { listValue, stringValue } from '../shared/text';

function missingFieldsFor(summary: OrionSummary): string[] {
	const missing: string[] = [];
	if (!summary.site_type) missing.push('site type');
	if (!summary.primary_work) missing.push('primary_work');
	if (!summary.audience) missing.push('audience');
	if (!summary.business_type) missing.push('business type');
	return missing;
}

export function mergeSiteProfileSummary(previous: OrionSummary | null, next: OrionSummary): OrionSummary {
	if (!previous) {
		return {
			...next,
			missing_fields: missingFieldsFor(next),
		};
	}

	const previousSummary = previous as Record<string, unknown>;
	const nextSummary = next as Record<string, unknown>;

	const merged: OrionSummary = {
		admin_message: stringValue(nextSummary.admin_message) || stringValue(previousSummary.admin_message) || undefined,
		context: (nextSummary.context as Record<string, unknown>) || (previousSummary.context as Record<string, unknown>) || null,
		model_status: stringValue(nextSummary.model_status) || stringValue(previousSummary.model_status) || undefined,
		model_input:
			((nextSummary.model_input as Record<string, unknown>) ?? null) ||
			((previousSummary.model_input as Record<string, unknown>) ?? null) ||
			undefined,
		suggested_profile_key:
			stringValue(nextSummary.suggested_profile_key) || stringValue(previousSummary.suggested_profile_key),
		site_type: stringValue(nextSummary.site_type) || stringValue(previousSummary.site_type),
		business_type: stringValue(nextSummary.business_type) || stringValue(previousSummary.business_type),
		primary_work:
			stringValue(nextSummary.primary_work) ||
			stringValue(nextSummary.work) ||
			stringValue(previousSummary.primary_work) ||
			stringValue(previousSummary.work),
		audience: stringValue(nextSummary.audience) || stringValue(previousSummary.audience),
		tone: listValue(nextSummary.tone).length ? listValue(nextSummary.tone) : listValue(previousSummary.tone),
		suggested_templates: listValue(nextSummary.suggested_templates).length
			? listValue(nextSummary.suggested_templates)
			: listValue(previousSummary.suggested_templates),
		suggested_default_pages: listValue(nextSummary.suggested_default_pages).length
			? listValue(nextSummary.suggested_default_pages)
			: listValue(previousSummary.suggested_default_pages),
		suggested_media_roles: listValue(nextSummary.suggested_media_roles).length
			? listValue(nextSummary.suggested_media_roles)
			: listValue(previousSummary.suggested_media_roles),
		suggested_collections: listValue(nextSummary.suggested_collections).length
			? listValue(nextSummary.suggested_collections)
			: listValue(previousSummary.suggested_collections),
		deferred_to_site_config: listValue(nextSummary.deferred_to_site_config).length
			? listValue(nextSummary.deferred_to_site_config)
			: listValue(previousSummary.deferred_to_site_config),
		missing_fields: [],
	};

	merged.missing_fields = missingFieldsFor(merged);
	return merged;
}
