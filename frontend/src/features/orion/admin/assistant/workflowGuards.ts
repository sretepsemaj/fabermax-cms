import type {
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../core/types';
import type { OrionContactProposal, OrionContactSummary } from '../../core/workflow/contactPage';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from '../../core/workflow/siteSettings';
import type { OrionSiteProfileProposal, OrionSummary } from '../../core/workflow/siteProfile';

export function isSiteProfileSummary(summary: OrionWorkflowSummary | null): summary is OrionSummary {
	return Boolean(summary && 'suggested_profile_key' in summary);
}

export function isSiteProfileProposal(proposal: OrionWorkflowState['proposal']): proposal is OrionSiteProfileProposal {
	return Boolean(proposal && 'profile_key' in proposal);
}

export function isSiteSummary(summary: OrionWorkflowSummary | null): summary is OrionSiteSummary {
	return Boolean(summary && 'site_name' in summary);
}

export function isSiteProposal(proposal: OrionWorkflowState['proposal']): proposal is OrionSiteProposal {
	return Boolean(proposal && 'default_seo_title' in proposal);
}

export function isSitePatchProposal(proposal: OrionWorkflowState['proposal']): proposal is OrionSitePatchProposal {
	return Boolean(proposal && 'changes' in proposal);
}

export function isContactSummary(summary: OrionWorkflowSummary | null): summary is OrionContactSummary {
	return Boolean(summary && 'capabilities' in summary && (summary as OrionContactSummary).template === 'contact');
}

export function isContactProposal(proposal: OrionWorkflowState['proposal']): proposal is OrionContactProposal {
	return Boolean(proposal && 'content' in proposal && (proposal as OrionContactProposal).template === 'contact');
}
