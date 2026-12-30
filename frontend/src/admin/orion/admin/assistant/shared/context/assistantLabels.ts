import {
	buildSharedAssistantLabels,
	fallbackSharedLabels,
	type OrionAssistantUiLabels,
} from './labels';
import {
	buildAdminHomeAssistantLabels,
	fallbackAdminHomeLabels,
	type OrionAdminHomeLabels,
} from '../../admin-home/context/labels';
import {
	buildSiteProfileAssistantLabels,
	fallbackSiteProfileLabels,
	type OrionSiteProfileLabels,
} from '../../site-profile/context/labels';
import {
	buildSiteConfigAssistantLabels,
	fallbackSiteConfigLabels,
	type OrionSiteConfigLabels,
} from '../../site-config/context/labels';
import {
	buildHeaderNavAssistantLabels,
	fallbackHeaderNavLabels,
	type OrionHeaderNavLabels,
} from '../../header-nav/context/labels';
import {
	buildSiteProfileWorkflowLabels,
	fallbackSiteProfileWorkflowLabels,
	type OrionSiteProfileWorkflowLabels,
} from '../../../../core/workflow/site-profile/labels';
import {
	buildSiteConfigWorkflowLabels,
	fallbackSiteConfigWorkflowLabels,
	type OrionSiteConfigWorkflowLabels,
} from '../../../../core/workflow/site-config/labels';

type Translate = (key: string, fallback: string) => string;

export type OrionAssistantLabelPayload =
	& OrionAssistantUiLabels
	& OrionAdminHomeLabels
	& OrionSiteProfileLabels
	& OrionSiteConfigLabels
	& OrionHeaderNavLabels
	& OrionSiteProfileWorkflowLabels
	& OrionSiteConfigWorkflowLabels;

export function buildOrionAssistantLabels(t: Translate): OrionAssistantLabelPayload {
	return {
		...buildSharedAssistantLabels(t),
		...buildAdminHomeAssistantLabels(t),
		...buildSiteProfileAssistantLabels(t),
		...buildSiteConfigAssistantLabels(t),
		...buildHeaderNavAssistantLabels(t),
		...buildSiteProfileWorkflowLabels(t),
		...buildSiteConfigWorkflowLabels(t),
	};
}

export const fallbackLabels: OrionAssistantLabelPayload = {
	...fallbackSharedLabels,
	...fallbackAdminHomeLabels,
	...fallbackSiteProfileLabels,
	...fallbackSiteConfigLabels,
	...fallbackHeaderNavLabels,
	...fallbackSiteProfileWorkflowLabels,
	...fallbackSiteConfigWorkflowLabels,
};
