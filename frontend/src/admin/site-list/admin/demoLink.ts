import type { AstroCookies } from 'astro';

import { appOriginForSiteAddress } from '../../../lib/appAddress';

// Set by /admin/demo from a demo link; the backend reads DEMO_COOKIE too
// (DEMO_COOKIE in backend/app/services/sites/demo_link.py).
export const DEMO_COOKIE = 'fm_demo';
export const DEMO_EMAIL_COOKIE = 'fm_demo_email';

/** Sign-up on the app's address with the demo link's invite filled in, or null without one. */
export function demoSignupUrl(url: URL, cookies: AstroCookies): string | null {
	const token = cookies.get(DEMO_COOKIE)?.value ?? '';
	const email = cookies.get(DEMO_EMAIL_COOKIE)?.value ?? '';
	if (!token || !email) return null;
	const query = new URLSearchParams({ email, invite_token: token });
	return `${appOriginForSiteAddress(url) ?? ''}/admin/signup?${query}`;
}
