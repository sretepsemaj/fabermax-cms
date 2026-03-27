import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../api';
import { getAdminMe } from './auth';

import { getAdminAbout, getAdminContact, getAdminImage, getAdminImages, getAdminPages, getAdminSite, getAdminStory } from './dataAPI';
import type { AboutConfig, ContactConfig, ImagesResponse, SiteConfig, SitePage, StoryResponse } from '../types';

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

export async function loadAdminSiteConfig(Astro: AstroGlobal): Promise<SiteConfig> {
	return await getAdminSite({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminAboutConfig(Astro: AstroGlobal): Promise<AboutConfig> {
	return await getAdminAbout({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminImages(Astro: AstroGlobal): Promise<ImagesResponse> {
	const data = await getAdminImages({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
	return Array.isArray(data) ? data : [];
}

export async function loadAdminImage(Astro: AstroGlobal, fileBase: string): Promise<unknown> {
	return await getAdminImage(fileBase, { apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminStory(Astro: AstroGlobal): Promise<StoryResponse> {
	const data = await getAdminStory({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
	return Array.isArray(data) ? data : [];
}

export async function loadAdminContactConfig(Astro: AstroGlobal): Promise<ContactConfig> {
	return await getAdminContact({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminPages(Astro: AstroGlobal): Promise<SitePage[]> {
	const data = await getAdminPages({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
	return Array.isArray(data) ? data : [];
}
