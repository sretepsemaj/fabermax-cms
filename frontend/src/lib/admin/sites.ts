import { redirectWithErrorKey } from './actionMessages';
import { apiFetch } from '../api';

// After login on the app's address (cms.fabermax.com), the user moves to
// their site's own address (<slug>.cms.fabermax.com). Its login cookie only
// works there, so the move goes through a single-use handoff code.

export type AdminSite = {
	slug: string;
	name: string;
	role: string;
	address: string;
	admin_url: string;
	// True when this request came in on the site's own address.
	current: boolean;
	// "customer", "demo" or "said_no". Only a customer site may go public.
	stage: string;
};

export const SITE_STAGES = ['customer', 'demo', 'said_no'] as const;

/** FaberMax only: mark a site as a customer, a demo or said no. */
export async function setSiteStage(siteSlug: string, stage: string, headers: HeadersInit): Promise<void> {
	const requestHeaders = new Headers(headers);
	requestHeaders.set('Content-Type', 'application/json');
	await apiFetch(`/admin/v1/sites/${encodeURIComponent(siteSlug)}/stage`, {
		method: 'PUT',
		headers: requestHeaders,
		body: JSON.stringify({ stage }),
	});
}

export async function getMySites(headers: HeadersInit): Promise<AdminSite[]> {
	const data = await apiFetch<{ items?: AdminSite[] }>('/admin/v1/auth/sites', { headers });
	return Array.isArray(data.items) ? data.items : [];
}

/** An address on the site's own domain that arrives there logged in. */
export async function startHandoff(siteSlug: string, headers: HeadersInit): Promise<string> {
	const requestHeaders = new Headers(headers);
	requestHeaders.set('Content-Type', 'application/json');
	const data = await apiFetch<{ redirect_url: string }>('/admin/v1/auth/handoff', {
		method: 'POST',
		headers: requestHeaders,
		body: JSON.stringify({ site_slug: siteSlug }),
	});
	return data.redirect_url;
}

/**
 * Where a user goes right after logging in: this address's admin when it is
 * one of their sites, straight to their only site, or a list to choose from.
 */
export async function adminDestinationAfterLogin(headers: HeadersInit): Promise<string | null> {
	const sites = await getMySites(headers);
	if (sites.some((site) => site.current)) return '/admin';
	if (sites.length === 1) return startHandoff(sites[0].slug, headers);
	if (sites.length > 1) return '/admin/sites';
	return null;
}

/** The redirect after login or signup, given the Set-Cookie of the new session. */
export async function locationAfterSignIn(setCookie: string | null): Promise<string> {
	const session = setCookie ? setCookie.split(';', 1)[0] : '';
	try {
		return (await adminDestinationAfterLogin({ cookie: session }))
			?? redirectWithErrorKey('/admin/auth', 'admin.auth.no_sites');
	} catch {
		return '/admin';
	}
}


export type DemoLink = { url: string; email: string; expires_at: string };

/** FaberMax only: a demo link for a Demo site's owner. Its token is shown once. */
export async function createDemoLink(siteSlug: string, email: string, headers: HeadersInit): Promise<DemoLink> {
	const requestHeaders = new Headers(headers);
	requestHeaders.set('Content-Type', 'application/json');
	return apiFetch<DemoLink>(`/admin/v1/sites/${encodeURIComponent(siteSlug)}/demo-link`, {
		method: 'POST',
		headers: requestHeaders,
		body: JSON.stringify({ email }),
	});
}
