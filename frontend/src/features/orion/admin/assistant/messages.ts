import type { OrionAssistantState, OrionLabels, OrionMessage, OrionPageContext } from '../../core/types';
import { siteTypeCard } from '../../core/workflow/siteProfile/cards/siteType';

export function createSeedMessage(context: OrionPageContext): OrionMessage {
	if (context.key === 'admin_home') {
		return {
			role: 'assistant',
			text: context.prompt,
			actions: [
				{
					id: 'start_step_01',
					label: 'Start Step 01',
				},
			],
		};
	}

	if (context.key === 'site_profile') {
		return {
			role: 'assistant',
			text: `${context.step}: ${context.title}

${siteTypeCard.entryMessage}`,
		};
	}

	return {
		role: 'assistant',
		text: `${context.step}: ${context.title}

${context.prompt}`,
	};
}

export function createSiteTransitionMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: `${labels.siteConfigStep}: ${labels.siteConfigTitle}

${labels.siteConfigTransition}

${labels.siteConfigPrompt}`,
	};
}

export function createPagesSeedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: `${labels.pagesStep}: ${labels.pagesTitle}

${labels.pagesPrompt}`,
	};
}

export function messagesForPath(
	state: OrionAssistantState,
	pathname: string,
	context: OrionPageContext,
): OrionMessage[] {
	const existing = state.messagesByPath[pathname];
	if (existing?.length) {
		if (
			context.key === 'admin_home' &&
			existing.length === 1 &&
			existing[0]?.role === 'assistant' &&
			!existing[0]?.actions?.some((action) => action.id === 'start_step_01')
		) {
			const seeded = [createSeedMessage(context)];
			state.messagesByPath[pathname] = seeded;
			return seeded;
		}
		if (existing.length === 1 && existing[0]?.role === 'assistant' && !existing[0]?.actions?.length) {
			const seeded = [createSeedMessage(context)];
			state.messagesByPath[pathname] = seeded;
			return seeded;
		}
		return existing;
	}
	const seeded = [createSeedMessage(context)];
	state.messagesByPath[pathname] = seeded;
	return seeded;
}

export function appendMessageForPath(
	state: OrionAssistantState,
	pathname: string,
	context: OrionPageContext,
	message: OrionMessage,
): void {
	const next = messagesForPath(state, pathname, context);
	next.push(message);
	state.messagesByPath[pathname] = next;
}

export function resetMessagesForPath(
	state: OrionAssistantState,
	pathname: string,
	context: OrionPageContext,
): void {
	state.messagesByPath[pathname] = [createSeedMessage(context)];
}
