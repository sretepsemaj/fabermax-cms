import { handleHeaderNavSaveCompletion } from '../../header-nav/controller/completion';
import { handleSiteConfigSaveCompletion } from '../../site-config/controller/completion';
import { handleSiteProfileSaveCompletion } from '../../site-profile/controller/completion';
import type { AssistantControllerStore } from './state';

export function handleSaveCompletions(
	store: AssistantControllerStore,
	searchParams: URLSearchParams,
): void {
	if (handleSiteProfileSaveCompletion(store, searchParams)) return;
	if (handleSiteConfigSaveCompletion(store, searchParams)) return;
	handleHeaderNavSaveCompletion(store, searchParams);
}
