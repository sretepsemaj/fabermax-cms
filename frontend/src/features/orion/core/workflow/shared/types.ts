import type { OrionContactProposal, OrionContactSummary } from '../contactPage/types';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from '../siteConfig/types';
import type { OrionSiteProfileProposal, OrionSummary } from '../siteProfile/types';

export type OrionWorkflowSummary = OrionSummary | OrionSiteSummary | OrionContactSummary;

export type OrionWorkflowProposal =
	| OrionSiteProfileProposal
	| OrionSiteProposal
	| OrionSitePatchProposal
	| OrionContactProposal;
