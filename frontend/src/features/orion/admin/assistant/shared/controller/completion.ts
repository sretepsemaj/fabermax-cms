import { handleSiteConfigSaveCompletion } from '../../siteConfig/controller/completion';
import { handleSiteProfileSaveCompletion } from '../../siteProfile/controller/completion';
import type { AssistantControllerStore } from './state';

export function handleSaveCompletions(
	store: AssistantControllerStore,
	searchParams: URLSearchParams,
): void {
	if (handleSiteProfileSaveCompletion(store, searchParams)) return;
	handleSiteConfigSaveCompletion(store, searchParams);
}
