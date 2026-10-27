// Server only. Every site has its own address, <slug>.<base domain>; the
// app itself (landing pages, login, sign-up) lives on the base domain:
// cms.fabermax.com, or localhost:3000 in development. Keep the domains in step
// with CMS_SITE_BASE_DOMAINS in the backend (app/core/config.py).

function baseDomains(): string[] {
	const raw = (typeof process !== 'undefined' && process.env.CMS_SITE_BASE_DOMAINS) || 'cms.fabermax.com,localhost';
	return raw.split(',').map((domain) => domain.trim().toLowerCase().replace(/^\.+|\.+$/g, '')).filter(Boolean);
}

/** Whether `url` is on the app's own address, which shows the default (FaberMax) site. */
export function isAppAddress(url: URL): boolean {
	return baseDomains().includes(url.hostname.toLowerCase());
}

/** The app's own origin when `url` is on a site's address; null when it already is the app's. */
export function appOriginForSiteAddress(url: URL): string | null {
	const host = url.hostname.toLowerCase();
	for (const domain of baseDomains()) {
		const suffix = `.${domain}`;
		if (!host.endsWith(suffix)) continue;
		const label = host.slice(0, -suffix.length);
		if (label && !label.includes('.')) {
			return `${url.protocol}//${domain}${url.port ? `:${url.port}` : ''}`;
		}
	}
	return null;
}

/** The single login page, on the app's own address. */
export function appLoginUrl(url: URL, search = ''): string {
	return `${appOriginForSiteAddress(url) ?? ''}/admin/auth${search}`;
}
