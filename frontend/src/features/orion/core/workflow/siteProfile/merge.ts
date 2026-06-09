import type { OrionSummary } from './types';
import { listValue, stringValue } from '../shared/text';

function nextMissingFields(value: Record<string, unknown>, previous: Record<string, unknown>): string[] {
	if ('missing_fields' in value) return listValue(value.missing_fields);
	return listValue(previous.missing_fields);
}

export function mergeSiteProfileSummary(previous: OrionSummary | null, next: OrionSummary): OrionSummary {
	if (!previous) {
		return {
			...next,
			missing_fields: listValue((next as Record<string, unknown>).missing_fields),
		};
	}

	const previousSummary = previous as Record<string, unknown>;
	const nextSummary = next as Record<string, unknown>;

	return {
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
		suggested_templates: listValue(nextSummary.suggested_templates).length
			? listValue(nextSummary.suggested_templates)
			: listValue(previousSummary.suggested_templates),
		suggested_default_pages: listValue(nextSummary.suggested_default_pages).length
			? listValue(nextSummary.suggested_default_pages)
			: listValue(previousSummary.suggested_default_pages),
		deferred_to_site_config: listValue(nextSummary.deferred_to_site_config).length
			? listValue(nextSummary.deferred_to_site_config)
			: listValue(previousSummary.deferred_to_site_config),
		missing_fields: nextMissingFields(nextSummary, previousSummary),
	};
}
