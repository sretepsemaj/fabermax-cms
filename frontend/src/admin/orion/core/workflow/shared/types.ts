import type { OrionSiteProposal, OrionSiteSummary } from '../site-config/types';
import type { OrionSiteProfileProposal, OrionSummary } from '../site-profile/types';

export type OrionWorkflowSummary = OrionSummary | OrionSiteSummary;

export type OrionWorkflowProposal = OrionSiteProfileProposal | OrionSiteProposal;
