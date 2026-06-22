import type { OrionMessage, OrionPageContext } from '../../../../core/types';
import { siteTypeCard } from '../../../../core/workflow/siteProfile/cards/siteType';

export function createSiteProfileSeedMessage(context: OrionPageContext): OrionMessage {
	return {
		role: 'assistant',
		text: `${context.step}: ${context.title}

${siteTypeCard.entryMessage}`,
	};
}
