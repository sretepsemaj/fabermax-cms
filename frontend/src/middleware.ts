import { defineMiddleware } from 'astro:middleware';

import { apiFetch } from './lib/api';
import { appLoginUrl, appOriginForSiteAddress, isAppAddress } from './lib/appAddress';
import { demoSignupUrl } from './lib/demoLink';
import { runWithForwardedRequest } from './lib/requestContext';
import type { ApiError } from './lib/types';

// Addresses that belong to the app or the dev server, never to a site's pages.
const APP_PREFIXES = ['/admin', '/api', '/media', '/login', '/signup', '/_astro', '/_image', '/node_modules', '/src'];

function isSitePage(pathname: string): boolean {
	if (pathname.startsWith('/@')) return false;
	if (APP_PREFIXES.some((prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`))) return false;
	return !/\.[a-z0-9]+$/i.test(pathname);
}

// There is one login and sign-up, on the app's own address; a site's
// address sends these there.
const APP_ONLY_PATHS = ['/admin/auth', '/admin/signup', '/login', '/signup'];

// Admin addresses that work before login or on any site.
const ADMIN_SITELESS_PREFIXES = ['/admin/auth', '/admin/signup', '/admin/sites', '/admin/action/auth', '/admin/demo'];

function isSiteAdminPage(pathname: string): boolean {
	if (!(pathname === '/admin' || pathname.startsWith('/admin/'))) return false;
	return !ADMIN_SITELESS_PREFIXES.some((prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`));
}

type SiteAccess = 'open' | 'login' | 'missing';

/**
 * Whether the visitor may use this address, must log in, or the address names
 * no site they may open. `probe` is any read on the site, public or admin.
 */
async function siteAccess(probe: string): Promise<SiteAccess> {
	try {
		await apiFetch(probe);
		return 'open';
	} catch (error) {
		const status = (error as ApiError)?.status;
		if (status === 401) return 'login';
		if (status === 404) return 'missing';
		// Let the page render and report the problem itself.
		return 'open';
	}
}

const SITE_NOT_AVAILABLE_HTML = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Site not available</title></head>
<body style="font-family: system-ui, sans-serif; max-width: 32rem; margin: 4rem auto; padding: 0 1rem;">
<h1>Site not available</h1>
<p>Your account does not have access to this site.</p>
<p><a href="/admin/auth">Log in with a different account</a></p>
</body></html>`;

export const onRequest = defineMiddleware((context, next) => {
	// The static export renders from a snapshot, without requests or a backend.
	if (context.isPrerendered) return next();

	return runWithForwardedRequest(context.request, context.url, async () => {
		const { pathname } = context.url;
		const appOrigin = appOriginForSiteAddress(context.url);
		if (appOrigin && APP_ONLY_PATHS.includes(pathname)) {
			const target = pathname === '/signup' || pathname === '/admin/signup' ? '/admin/signup' : '/admin/auth';
			return context.redirect(`${appOrigin}${target}${context.url.search}`, 302);
		}
		if (isSiteAdminPage(pathname) && (await siteAccess('/admin/v1/site-config')) === 'missing') {
			// Logged in, but not to this site. A 401 falls through to the page's own login redirect.
			return new Response(SITE_NOT_AVAILABLE_HTML, {
				status: 404,
				headers: { 'Content-Type': 'text/html; charset=utf-8', 'X-Robots-Tag': 'noindex, nofollow', ...(pathname === '/admin/preview' ? { 'Cache-Control': 'private, no-store' } : {}) },
			});
		}

		// A member of the site (the admin read works) sees its pages with the
		// admin bar; anyone else gets the public read's answer.
		const member = isSitePage(pathname) && (await siteAccess('/admin/v1/site-config')) === 'open';
		context.locals.siteMember = member;
		const access = isSitePage(pathname) && !member ? await siteAccess('/public/v1/site-config') : 'open';
		if (access === 'login') return context.redirect(appLoginUrl(context.url), 302);

		// A business opening its demo link sees the home page only; every other
		// page of the site leads to sign-up, with their invite filled in.
		const demoSignup = isSitePage(pathname) && !member && access === 'open' ? demoSignupUrl(context.url, context.cookies) : null;
		if (demoSignup && pathname !== '/') return context.redirect(demoSignup, 302);
		context.locals.demoSignupUrl = demoSignup ?? undefined;

		let response = await next();
		if (access === 'missing') {
			// The page renders its "not found" view; the status must say so too.
			response = new Response(response.body, { status: 404, headers: response.headers });
		}
		// Pages served by the CMS are for the people who work on the site;
		// visitors and search engines get the exported site instead. The
		// exception is the app's own address, whose pages are FaberMax's
		// public site.
		const publicPage = isAppAddress(context.url) && isSitePage(pathname) && response.status === 200;
		if (publicPage) return response;
		try {
			if (pathname !== '/admin/preview' || !response.headers.has('X-Robots-Tag')) {
				response.headers.set('X-Robots-Tag', 'noindex, nofollow');
			}
		} catch {
			// Some responses, such as redirects, have immutable headers.
		}
		return response;
	});
});
