import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../lib/api';
import { getCmsPageByPath, getCmsPages } from './api';
import type { CmsPage } from '../core/types';

function getSsrApiBaseUrl(Astro: AstroGlobal): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${Astro.url.origin}${normalized}`;
		return normalized;
	}
	return `${Astro.url.origin}/api`;
}

export async function loadCmsPages(Astro: AstroGlobal): Promise<CmsPage[]> {
	return await getCmsPages({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadPage(Astro: AstroGlobal, path: string): Promise<CmsPage> {
	return await getCmsPageByPath(path, { apiBaseUrl: getSsrApiBaseUrl(Astro) });
}
