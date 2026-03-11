import type { SiteConfig } from './types';

let cachedSiteConfig: SiteConfig | null = null;
let cachedAt = 0;
let inFlight: Promise<SiteConfig> | null = null;

const CACHE_TTL_MS = 60_000;

function normalizeApiBase(apiBase: string): string {
  const trimmed = String(apiBase || '').trim();
  if (!trimmed) return '';

  if (trimmed.startsWith('/')) return trimmed;

  const base = trimmed.endsWith('/') ? trimmed : `${trimmed}/`;
  if (base.endsWith('/api/') || base.endsWith('/api')) return base;
  return new URL('api/', base).toString();
}

function toSiteEndpoint(origin: string, apiBase: string | undefined): URL {
  if (!apiBase) return new URL('/api/content/site', origin);
  const normalized = normalizeApiBase(apiBase);
  if (normalized.startsWith('/')) return new URL(`${normalized.replace(/\/$/, '')}/content/site`, origin);
  return new URL('content/site', normalized);
}

export async function getSiteConfig(origin: string, apiBaseOverride?: string): Promise<SiteConfig> {
  const now = Date.now();

  const isServer = typeof window === 'undefined';

  // return fresh cached value
  if (!isServer && cachedSiteConfig && now - cachedAt < CACHE_TTL_MS) {
    return cachedSiteConfig;
  }

  // if a request is already running, reuse it
  if (inFlight) {
    return inFlight;
  }

  inFlight = (async () => {
    try {
      const apiBase =
        typeof apiBaseOverride === 'string' && apiBaseOverride.trim()
          ? apiBaseOverride
          : ((import.meta as any).env?.PUBLIC_API_BASE_URL as string | undefined);
      const endpoint = toSiteEndpoint(origin, apiBase);

      let res: Response;
      try {
        res = await fetch(endpoint, { headers: { Accept: 'application/json' } });
      } catch (e) {
        const fallbackHosts: string[] = [];
        if (endpoint.hostname.endsWith('.local')) fallbackHosts.push('localhost');
        if (endpoint.hostname === 'localhost') fallbackHosts.push('127.0.0.1');

        let fallbackRes: Response | null = null;
        for (const host of fallbackHosts) {
          try {
            const fallback = new URL(endpoint.toString());
            fallback.hostname = host;
            fallbackRes = await fetch(fallback, { headers: { Accept: 'application/json' } });
            break;
          } catch {
            fallbackRes = null;
          }
        }

        if (!fallbackRes) {
          cachedSiteConfig = { siteName: 'My Site', logoPath: '', navItems: [] };
          cachedAt = Date.now();
          return cachedSiteConfig;
        }

        res = fallbackRes;
      }

      if (!res.ok) {
        cachedSiteConfig = { siteName: 'My Site', logoPath: '', navItems: [] };
        cachedAt = Date.now();
        return cachedSiteConfig;
      }

      const data = await res.json();

      const siteConfig: SiteConfig = {
        siteName: typeof data?.siteName === "string" ? data.siteName : "My Site",
        logoPath: typeof data?.logoPath === "string" ? data.logoPath : "",
        navItems: Array.isArray(data?.navItems) ? data.navItems : [],
      };

      if (!isServer) {
        cachedSiteConfig = siteConfig;
        cachedAt = Date.now();
      }

      return siteConfig;
    } catch {
      const fallback = { siteName: 'My Site', logoPath: '', navItems: [] };
      if (!isServer) {
        cachedSiteConfig = fallback;
        cachedAt = Date.now();
      }
      return fallback;
    } finally {
      inFlight = null;
    }
  })();

  return inFlight;
}