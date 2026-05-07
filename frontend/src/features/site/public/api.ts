import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';

import { normalizeSiteSettings } from '../core/normalize';
import type { SiteSettings } from '../core/types';

export async function getSiteSettings(options: BaseOptions = {}): Promise<SiteSettings> {
	const data = await apiFetch<unknown>('/public/v1/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeSiteSettings(data);
}
