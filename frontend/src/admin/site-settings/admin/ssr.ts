import type { AstroGlobal } from 'astro';

import { forwardCookieHeaders, getSsrApiBaseUrl } from '../../../lib/ssr';
import { getAdminSiteConfig } from './api';
import type { SiteConfig } from '../core/types';

// The editor and its enclosing admin layout share one settings read per request.
const requests = new WeakMap<Request, Promise<SiteConfig>>();
export function loadAdminSiteConfig(Astro: AstroGlobal): Promise<SiteConfig> {
	let result = requests.get(Astro.request);
	if (!result) {
		result = getAdminSiteConfig({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
		requests.set(Astro.request, result);
	}
	return result;
}
