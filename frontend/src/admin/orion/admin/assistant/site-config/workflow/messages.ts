// Orion's replies: an answer with an optional switch-card button, and the
// edit prompt for a card.
import { getSiteConfigCardByKey } from '../../../../core/workflow/site-config';
import type { OrionMessage, OrionMessageAction } from '../../../../core/types';
import type { OrionSiteConfigLabels } from '../context/labels';
import { cardEditPrompt, switchLabelForCard } from './text';
import { SWITCH_ACTION_CARD_KEYS } from './types';

function switchActionForDecision(decision: {
	offer_navigation?: boolean;
	target_card_key?: string | null;
}, labels: OrionSiteConfigLabels): OrionMessageAction | null {
	if (!decision.offer_navigation) return null;
	const targetCard = getSiteConfigCardByKey(decision.target_card_key);
	if (!targetCard) return null;

	const actionId = `switch_to_${targetCard.cardKey}` as OrionMessageAction['id'];
	if (!SWITCH_ACTION_CARD_KEYS[actionId]) return null;

	return {
		id: actionId,
		label: switchLabelForCard(targetCard.cardKey, labels),
	};
}

export function appendDecisionAnswer(
	decision: {
		answer?: string | null;
		offer_navigation?: boolean;
		target_card_key?: string | null;
	},
	appendMessage: (message: OrionMessage) => void,
	fallbackText: string,
	labels: OrionSiteConfigLabels,
): void {
	const switchAction = switchActionForDecision(decision, labels);
	appendMessage({
		role: 'assistant',
		text: decision.answer || fallbackText,
		actions: switchAction ? [switchAction] : undefined,
	});
}

export function createSiteConfigEditMessage(
	activeCardKey: string | null | undefined,
	labels: OrionSiteConfigLabels,
): OrionMessage {
	return {
		role: 'assistant',
		text: cardEditPrompt(activeCardKey, labels),
	};
}
