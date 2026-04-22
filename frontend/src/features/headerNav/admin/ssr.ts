import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../lib/api';
import { forwardCookieHeaders } from '../../../lib/ssr';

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

export async function loadAdminHeaderNavSettings(
	Astro: AstroGlobal,
): Promise<HeaderNavSettings> {
	return getAdminHeaderNavSettings({
		apiBaseUrl: getSsrApiBaseUrl(Astro),
		headers: forwardCookieHeaders(Astro),
	});
}