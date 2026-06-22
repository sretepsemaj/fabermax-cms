import type { OrionLabels, OrionMessage } from '../../../../core/types';
import { getSiteConfigCardByKey } from '../../../../core/workflow/siteConfig';

export function createSiteConfigTransitionMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: `${labels.siteConfigStep}: ${labels.siteConfigTitle}

${labels.siteConfigTransition}

${labels.siteConfigPrompt}`,
	};
}

export function createSiteConfigResetMessage(): OrionMessage {
	const brandingCard = getSiteConfigCardByKey('branding');
	return {
		role: 'assistant',
		text:
			brandingCard?.entryMessage ||
			'We’re back on Branding. This card controls the site name, optional logo path, and optional logo alt text.',
		replaceKey: 'site-config-card-entry',
	};
}
