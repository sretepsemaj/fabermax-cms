import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';
import { normalizeCmsPage } from '../core/normalize';
import { normalizeCmsPagePath } from '../core/pagePaths';
import type { CmsPage } from '../core/types';
import { normalizeSiteSettings } from '../../site/core/normalize';
import type { NavItem } from '../../headerNav/core/types';
import type { SiteSettings } from '../../site/core/types';
import { deriveNavItemsFromCmsPages } from './deriveNavItems';
import type { HeaderNavSettings } from '../../headerNav/core/types';
import { normalizeHeaderNavSettings } from '../../headerNav/core/normalize';

export async function getCmsPages(options: BaseOptions = {}): Promise<CmsPage[]> {
  const data = await apiFetch<unknown[]>('/content/pages', {
    apiBaseUrl: options.apiBaseUrl,
    headers: options.headers,
  });
  return Array.isArray(data) ? data.map((item) => normalizeCmsPage(item)) : [];
}

export async function getCmsPageByPath(path: string, options: BaseOptions = {}): Promise<CmsPage> {
  const qs = `?path=${encodeURIComponent(normalizeCmsPagePath(path))}`;
  const data = await apiFetch<unknown>(`/content/pages/by-path${qs}`, {
    apiBaseUrl: options.apiBaseUrl,
    headers: options.headers,
  });
  return normalizeCmsPage(data);
}

export async function getSiteSettings(options: BaseOptions = {}): Promise<SiteSettings> {
  const data = await apiFetch<unknown>('/content/site', {
    apiBaseUrl: options.apiBaseUrl,
    headers: options.headers,
  });
  return normalizeSiteSettings(data);
}

export async function getSiteConfig(
  options: BaseOptions = {},
): Promise<{ site: SiteSettings; headerNav: HeaderNavSettings; navItems: NavItem[] }> {
  const site = await getSiteSettings(options);

  let headerNav: HeaderNavSettings;
  try {
    const data = await apiFetch<unknown>('/content/header-nav', {
			apiBaseUrl: options.apiBaseUrl,
			headers: options.headers,
		});
		headerNav = normalizeHeaderNavSettings(data);
  } catch (e) {
		const apiBaseUrl = options.apiBaseUrl;
		const endpoint = '/content/header-nav';
		const requestedUrl = `${String(apiBaseUrl || '').replace(/\/+$/, '')}${endpoint}`;
		const maybeStatus = e && typeof e === 'object' && 'status' in e ? (e as any).status : undefined;
		const maybeDetail = e && typeof e === 'object' && 'detail' in e ? (e as any).detail : undefined;
		console.error('[public header-nav] fetch failed', {
			apiBaseUrl,
			endpoint,
			requestedUrl,
			status: maybeStatus,
			detail: maybeDetail,
			error: e,
		});

    headerNav = {
      id: 1,
      layoutPreset: 'logo-left-links-right',
      sticky: false,
      backgroundColor: null,
      textColor: null,
      borderColor: null,
      useSiteNameFallback: true,
      navFontFamily: null,
      navFontSize: 'md',
      navFontWeight: 'normal',
      headerHeight: 'standard',
      linkSpacing: 'normal',
      ctaEnabled: false,
      ctaLabel: null,
      ctaHref: null,
      ctaBackgroundColor: null,
      ctaTextColor: null,
    };
  }

  let navItems: NavItem[] = [];
  try {
    const pages = await getCmsPages(options);
    navItems = deriveNavItemsFromCmsPages(pages);
  } catch {
    navItems = [];
  }

  return { site, headerNav, navItems };
}
