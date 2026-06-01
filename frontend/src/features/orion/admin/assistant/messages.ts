import { createSeedMessage } from '../../core/messages';
import type { OrionAssistantState, OrionMessage, OrionPageContext } from '../../core/types';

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
