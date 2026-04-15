import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../lib/api';

import { getAdminHeaderNavSettings } from './api';
import type { HeaderNavSettings } from '../core/types';

function getSsrApiBaseUrl(Astro: AstroGlobal): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);

	if (normalized) {
		if (normalized.startsWith('/')) return `${Astro.url.origin}${normalized}`;
		return normalized;
	}

	return `${Astro.url.origin}/api`;
}

function forwardCookieHeaders(Astro: AstroGlobal): { cookie: string } {
	return {
		cookie: Astro.request.headers.get('cookie') ?? '',
	};
}

export async function loadAdminHeaderNavSettings(Astro: AstroGlobal): Promise<HeaderNavSettings> {
	return await getAdminHeaderNavSettings({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}
