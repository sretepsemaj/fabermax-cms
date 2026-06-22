import type { DomainResetContext } from '../../shared/types/domainController';
import { createSiteConfigResetMessage } from '../messages/bootstrap';
import { focusSiteConfigCard } from './focus';

export function resetSiteConfigAssistantState({ pathname, state }: DomainResetContext): boolean {
	state.messagesByPath[pathname] = [createSiteConfigResetMessage()];
	focusSiteConfigCard('branding');
	return true;
}
