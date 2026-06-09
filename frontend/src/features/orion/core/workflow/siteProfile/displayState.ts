import type { OrionWorkflowState } from '../../types';
import type { SiteProfile } from '../../../../siteProfile/core/types';
import {
	siteProfileDisplayFromProposal,
	siteProfileDisplayFromSummary,
	type SiteProfileDisplay,
} from './displayView';
import type { OrionSiteProfileProposal, OrionSummary } from './types';

export type StagedSiteProfileDisplay = {
	source: 'staged_proposal' | 'staged_summary';
	workflowStep: OrionWorkflowState['step'];
	display: SiteProfileDisplay;
};

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function isSiteProfileSummary(value: unknown): value is OrionSummary {
	if (!isRecord(value)) return false;
	return (
		typeof value.site_type === 'string' &&
		typeof value.business_type === 'string' &&
		typeof value.primary_work === 'string' &&
		typeof value.audience === 'string' &&
		Array.isArray(value.suggested_default_pages) &&
		Array.isArray(value.suggested_templates) &&
		Array.isArray(value.suggested_media_roles) &&
		Array.isArray(value.suggested_collections)
	);
}

function isSiteProfileProposal(value: unknown): value is OrionSiteProfileProposal {
	if (!isRecord(value)) return false;
	return (
		typeof value.profile_key === 'string' &&
		typeof value.label === 'string' &&
		typeof value.description === 'string' &&
		isRecord(value.media_vocabulary) &&
		Array.isArray(value.default_pages)
	);
}

export function hasStagedSiteProfileDisplay(workflow: OrionWorkflowState | null | undefined): boolean {
	if (!workflow || workflow.domain !== 'site_profile' || workflow.step === 'applied') return false;
	return isSiteProfileProposal(workflow.proposal) || isSiteProfileSummary(workflow.summary);
}

export function getStagedSiteProfileDisplay(
	workflow: OrionWorkflowState | null | undefined,
	saved: SiteProfile,
): StagedSiteProfileDisplay | null {
	if (!workflow || workflow.domain !== 'site_profile' || workflow.step === 'applied') return null;

	if (isSiteProfileProposal(workflow.proposal)) {
		return {
			source: 'staged_proposal',
			workflowStep: workflow.step,
			display: siteProfileDisplayFromProposal(workflow.proposal, saved),
		};
	}

	if (isSiteProfileSummary(workflow.summary)) {
		return {
			source: 'staged_summary',
			workflowStep: workflow.step,
			display: siteProfileDisplayFromSummary(workflow.summary, saved),
		};
	}

	return null;
}
