import { isConfirmationIntent } from '../shared/confirmation';
import type { SiteProfileRouteDecision, SiteProfileRouteInput } from './types';

export function routeSiteProfileMessage(input: SiteProfileRouteInput): SiteProfileRouteDecision {
	if (isConfirmationIntent(input.text) && input.workflow.summary) {
		return { kind: 'confirm_summary' };
	}

	if (input.workflow.step === 'summary_ready') {
		return { kind: 'collect_correction' };
	}

	return { kind: 'call_summary_model' };
}
