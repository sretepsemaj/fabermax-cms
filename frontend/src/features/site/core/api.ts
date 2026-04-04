import { apiFetch } from '../../../lib/api';
import { normalizeSiteSettings } from './normalize';
import type { SiteConfig } from './types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export async function getSite(options: BaseOptions = {}): Promise<SiteConfig> {
	const data = await apiFetch<unknown>('/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return {
		...normalizeSiteSettings(data),
		navItems: [],
	};
}
