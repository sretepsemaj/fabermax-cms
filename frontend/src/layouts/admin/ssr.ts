import type { AstroGlobal } from 'astro';
import { loadAdminSiteConfig } from '../../features/siteConfig/admin/ssr';

/** The fixed admin frame uses saved metadata, not the visitor's chrome. @clause DES-ADM-1 */
export async function loadAdminLayoutConfig(Astro: AstroGlobal) {
	return loadAdminSiteConfig(Astro).catch(() => null);
}
