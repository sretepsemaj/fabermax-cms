import type { AstroGlobal } from 'astro';

import { apiFetch } from '../../lib/api';
import { getSsrApiBaseUrl } from '../../lib/ssr';
import { fromSitePath, withBasePath } from '../../lib/publicPath';
import { normalizeSiteConfig } from '../site-settings/core/normalize';
import { normalizeHeaderNavSettings } from '../header/core/normalize';
import { normalizeFooterSettings } from '../footer/core/normalize';
import { normalizeCmsPage } from '../pages/core/normalize';
import { DEFAULT_SITE_THEME, resolveSiteTheme } from '../site-settings/core/theme';
import type { ResolvedSiteTheme, SiteConfig } from '../site-settings/core/types';
import type { HeaderNavSettings } from '../header/core/types';
import type { FooterSettings } from '../footer/core/types';
import type { CmsPage } from '../pages/core/types';
import { renderAppFrame, type AppFrame } from '../../site/app-frame';

/** The FaberMax site's look, as GET /public/v1/app-look gives it on every address. */
export interface AppLook {
	site: SiteConfig;
	header: HeaderNavSettings;
	footer: FooterSettings;
	pages: CmsPage[];
}

/** The admin's look: FaberMax's theme, and its logo when it has one. */
export interface AppAdminLook {
	theme: ResolvedSiteTheme;
	logo?: { src: string };
}

/** Short: signing in must never wait long on the look (DES-APP-3). */
export const APP_LOOK_TIMEOUT_MS = 2000;

const isObject = (value: unknown): value is Record<string, unknown> =>
	typeof value === 'object' && value !== null && !Array.isArray(value);

/** One line per failure; nothing is kept, so the next request tries again. */
function lookFailed(step: string, error: unknown): null {
	console.error(`[app look] ${step} failed, using the plain FaberMax frame: ${error instanceof Error ? error.message : String(error)}`);
	return null;
}

// The layout and a screen may both ask; one read per request, never across requests.
const requests = new WeakMap<Request, Promise<AppLook | null>>();

/**
 * Read the FaberMax site's look, or null when it cannot be read.
 * @clause DES-APP-1
 */
export function loadAppLook(Astro: AstroGlobal): Promise<AppLook | null> {
	let result = requests.get(Astro.request);
	if (!result) {
		result = readAppLook(getSsrApiBaseUrl(Astro));
		requests.set(Astro.request, result);
	}
	return result;
}

/** @clause DES-APP-3 */
export async function readAppLook(apiBaseUrl: string): Promise<AppLook | null> {
	try {
		const data = await apiFetch<unknown>('/public/v1/app-look', { apiBaseUrl, signal: AbortSignal.timeout(APP_LOOK_TIMEOUT_MS) });
		if (!isObject(data) || !isObject(data.site_config) || !isObject(data.header_nav) || !isObject(data.footer) || !Array.isArray(data.pages)) {
			throw Error('unexpected answer');
		}
		return {
			site: normalizeSiteConfig(data.site_config),
			header: normalizeHeaderNavSettings(data.header_nav),
			footer: normalizeFooterSettings(data.footer),
			pages: data.pages.map((page) => normalizeCmsPage(page)),
		};
	} catch (error) {
		return lookFailed('Reading the FaberMax look', error);
	}
}

/**
 * FaberMax's colours, fonts and logo for the admin, or the fixed default theme.
 * @clause DES-APP-2, DES-APP-3
 */
export function appAdminLook(look: AppLook | null): AppAdminLook {
	if (!look) return { theme: DEFAULT_SITE_THEME };
	try {
		const theme = resolveSiteTheme(look.site.theme);
		const logo = look.site.identity.logo_path?.trim();
		return { theme, ...(logo ? { logo: { src: withBasePath(logo) } } : {}) };
	} catch (error) {
		lookFailed('Reading the FaberMax theme', error);
		return { theme: DEFAULT_SITE_THEME };
	}
}

/**
 * The FaberMax site's header and footer for login and signup, or null for the plain frame.
 * @clause DES-APP-1, DES-APP-3
 */
export function appSiteFrame(look: AppLook | null, current: readonly string[]): AppFrame | null {
	if (!look) return null;
	try {
		return renderAppFrame({ site: look.site, pages: look.pages, header: look.header, footer: look.footer, current, href: fromSitePath, imageUrl: withBasePath });
	} catch (error) {
		return lookFailed('Drawing the FaberMax header and footer', error);
	}
}
