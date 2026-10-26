import type { AstroGlobal } from 'astro';

import { forwardCookieHeaders, getSsrApiBaseUrl } from '../../../lib/ssr';

import { getAdminHeaderNavSettings } from './api';
import type { AdminHeaderNavSettings } from '../core/types';


export async function loadAdminHeaderNavSettings(
	Astro: AstroGlobal,
): Promise<AdminHeaderNavSettings> {
	return getAdminHeaderNavSettings({
		apiBaseUrl: getSsrApiBaseUrl(Astro),
		headers: forwardCookieHeaders(Astro),
	});
}