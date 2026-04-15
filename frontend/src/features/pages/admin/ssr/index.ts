import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { getAdminMe } from '../../../../lib/admin/auth';

import {
	getAdminImage,
	getAdminImages,
	getAdminPage,
	getAdminPages,
	getAdminPageTemplate,
	getAdminPageTemplates,
	getAdminSite,
} from '../../core/api';
import type { CmsPage, CmsPageTemplateMetadata } from '../../core/types';
import type { SiteSettings } from '../../../site/core/types';
import type { ImagesResponse } from '../../../photos/core/types';

function getSsrApiBaseUrl(Astro: AstroGlobal): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${Astro.url.origin}${normalized}`;
		return normalized;
	}
	return `${Astro.url.origin}/api`;
}

export function forwardCookieHeaders(Astro: AstroGlobal): { cookie: string } {
	return {
		cookie: Astro.request.headers.get('cookie') ?? '',
	};
}

export async function requireAdminOrRedirect(Astro: AstroGlobal): Promise<Response | null> {
	try {
		await getAdminMe({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
		return null;
	} catch (e) {
		const maybeStatus = e && typeof e === 'object' && 'status' in e ? (e as any).status : undefined;
		if (maybeStatus === 401 || maybeStatus === 403) {
			return Astro.redirect('/admin/auth');
		}
		throw e;
	}
}

export async function loadAdminSiteConfig(Astro: AstroGlobal): Promise<SiteSettings> {
	return await getAdminSite({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminImages(Astro: AstroGlobal): Promise<ImagesResponse> {
	const data = await getAdminImages({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
	return Array.isArray(data) ? data : [];
}

export async function loadAdminImage(Astro: AstroGlobal, fileBase: string): Promise<unknown> {
	return await getAdminImage(fileBase, { apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminPages(Astro: AstroGlobal): Promise<CmsPage[]> {
	const data = await getAdminPages({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
	return Array.isArray(data) ? data : [];
}

export async function loadAdminPage(Astro: AstroGlobal, id: number): Promise<CmsPage> {
	return await getAdminPage(id, { apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminPageTemplates(Astro: AstroGlobal): Promise<CmsPageTemplateMetadata[]> {
	const data = await getAdminPageTemplates({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
	return Array.isArray(data) ? data : [];
}

export async function loadAdminPageTemplate(Astro: AstroGlobal, template: string): Promise<CmsPageTemplateMetadata> {
	return await getAdminPageTemplate(template, { apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}
