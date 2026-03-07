import type { SiteConfig } from './types';

let cachedSiteConfig: SiteConfig | null = null;
let cachedAt = 0;
let inFlight: Promise<SiteConfig> | null = null;

const CACHE_TTL_MS = 60_000;

function toSiteEndpoint(origin: string, apiBase: string | undefined): URL {
  if (!apiBase) return new URL('/api/content/site', origin);
  const base = apiBase.endsWith('/') ? apiBase : `${apiBase}/`;
  return new URL('content/site', base);
}

export async function getSiteConfig(origin: string): Promise<SiteConfig> {
  const now = Date.now();

  // return fresh cached value
  if (cachedSiteConfig && now - cachedAt < CACHE_TTL_MS) {
    return cachedSiteConfig;
  }

  // if a request is already running, reuse it
  if (inFlight) {
    return inFlight;
  }

  inFlight = (async () => {
    try {
      const apiBase = (import.meta as any).env?.PUBLIC_API_BASE_URL as string | undefined;
      const endpoint = toSiteEndpoint(origin, apiBase);

      let res: Response;
      try {
        res = await fetch(endpoint, { headers: { Accept: 'application/json' } });
      } catch (e) {
        // Node SSR sometimes fails to resolve mDNS hostnames like *.local.
        // If that happens, try the same URL but with localhost.
        if (endpoint.hostname.endsWith('.local')) {
          const fallback = new URL(endpoint.toString());
          fallback.hostname = 'localhost';
          res = await fetch(fallback, { headers: { Accept: 'application/json' } });
        } else {
          throw e;
        }
      }

      if (!res.ok) throw new Error(`Failed to load site config: ${res.status}`);

      const data = await res.json();

      const siteConfig: SiteConfig = {
        siteName: typeof data?.siteName === "string" ? data.siteName : "My Site",
        logoPath: typeof data?.logoPath === "string" ? data.logoPath : "",
        navItems: Array.isArray(data?.navItems) ? data.navItems : [],
      };

      cachedSiteConfig = siteConfig;
      cachedAt = Date.now();

      return siteConfig;
    } finally {
      inFlight = null;
    }
  })();

  return inFlight;
}