import type { SiteConfig } from './types';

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

function defaultSiteConfig(): SiteConfig {
  return { siteName: 'My Site', logoPath: '', navItems: [] };
}

function resolveApiBaseUrl(apiBaseOverride?: string): string | undefined {
  const fromOverride = typeof apiBaseOverride === 'string' ? apiBaseOverride.trim() : '';
  if (fromOverride) return fromOverride;

  if (import.meta.env.SSR) {
    const fromRuntime =
      (typeof process !== 'undefined' && process.env && (process.env.API_BASE_URL || process.env.API_PROXY_TARGET))
        ? (process.env.API_BASE_URL || process.env.API_PROXY_TARGET)
        : undefined;
    if (typeof fromRuntime === 'string' && fromRuntime.trim()) return fromRuntime.trim();
  }

  const fromPublic = import.meta.env.PUBLIC_API_BASE_URL as string | undefined;
  if (typeof fromPublic === 'string' && fromPublic.trim()) return fromPublic.trim();
  return undefined;
}

export async function getSiteConfig(origin: string, apiBaseOverride?: string): Promise<SiteConfig> {
  try {
    const apiBase = resolveApiBaseUrl(apiBaseOverride);

    const endpoint = toSiteEndpoint(origin, apiBase);
    const res = await fetch(endpoint, { headers: { Accept: 'application/json' } });
    if (!res.ok) return defaultSiteConfig();

    const data = await res.json();
    return {
      siteName: typeof data?.siteName === 'string' ? data.siteName : 'My Site',
      logoPath: typeof data?.logoPath === 'string' ? data.logoPath : '',
      navItems: Array.isArray(data?.navItems) ? data.navItems : [],
    };
  } catch {
    return defaultSiteConfig();
  }
}