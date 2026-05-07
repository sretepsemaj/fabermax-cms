import type { AstroGlobal } from 'astro';

import { forwardCookieHeaders, getSsrApiBaseUrl } from '../../../lib/ssr';
import { getAdminSite } from './api';
import type { SiteSettings } from '../core/types';

export async function loadAdminSiteSettings(Astro: AstroGlobal): Promise<SiteSettings> {
	return await getAdminSite({
		apiBaseUrl: getSsrApiBaseUrl(Astro),
		headers: forwardCookieHeaders(Astro),
	});
}
