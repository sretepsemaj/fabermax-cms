import type { AstroGlobal } from 'astro';
import { getSsrApiBaseUrl } from '../../../lib/ssr';
import { getSiteConfig } from '../../site-settings/public/api';
import type { SiteConfig } from '../../site-settings/core/types';

/** The Picture First adapter owns the response when a site's data is missing. */
export async function loadSiteConfig(Astro: AstroGlobal): Promise<SiteConfig | null> {
	return getSiteConfig({ apiBaseUrl: getSsrApiBaseUrl(Astro) }).catch(() => null);
}
