import { createHash } from 'node:crypto';
import { MappingError } from '../../../designs/picture-first/page-photos';
import type { AstroGlobal } from 'astro';
import type { SiteConfig } from '../../siteConfig/core/types';
import { getSsrApiBaseUrl } from '../../../lib/ssr';

const WAIT_MS = 2000;
interface SaveState {
  hash?: string;
  pending: boolean;
  next?: { hash: string; write: () => Promise<KeptCopy | null> };
}
const saves = new Map<string, SaveState>();
export interface KeptCopy { html: string; drawn_at: string }

/** One-line diagnostics: never print stacks, URL credentials or request cookies.
 * @clause DES-ALL-2
 */
export function copyFailure(host: string, path: string, error: unknown, technicalMessage?: string): void {
  const clean = (value: string) => value
    .replace(/[\r\n\x00-\x1f\x7f]/g, ' ')
    .replace(/[a-z][a-z0-9+.-]*:\/\/\S+/gi, '[URL]')
    .replace(/\b(cookie|authorization|password|token|secret)\s*[:=]\s*[^;,]*/gi, '$1=[redacted]')
    .replace(/\b(?:Bearer|Basic)\s+[A-Za-z0-9+/_=.\-]+/gi, '[credentials]')
    .slice(0, 500);
  const details = error instanceof MappingError ? [
    error.sectionPosition !== undefined ? ` section=${clean(String(error.sectionPosition))}` : '',
    error.sectionId !== undefined ? ` section_id=${clean(String(error.sectionId))}` : '',
    error.reasonCode !== undefined ? ` reason=${clean(String(error.reasonCode))}` : '',
  ].join('') : '';
  console.error(`Picture First site=${clean(host)} path=${clean(path)}${details}: ${clean(technicalMessage ?? (error instanceof Error ? error.message : String(error)))}`);
}

/** Server-only boundary; visitor origin never selects the internal API origin.
 * @clause DES-ALL-1
 */
export function pictureFirstCopies(Astro: AstroGlobal, site: SiteConfig, path: string) {
  const host = Astro.request?.headers.get('x-forwarded-host') || Astro.request?.headers.get('host') || Astro.url.host;
  const url = new URL('/internal/picture-first/copies', getSsrApiBaseUrl(Astro));
  const key = JSON.stringify([url.origin, site.id, host.toLowerCase(), path]);
  const request = async (method: 'GET' | 'PUT', html?: string): Promise<KeptCopy | null> => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout> | undefined;
    try {
      const target = new URL(url);
      if (method === 'GET') target.searchParams.set('path', path);
      return await Promise.race([
        Promise.resolve().then(async () => {
          const response = await fetch(target, { method, signal: controller.signal,
            headers: { 'x-forwarded-host': host, 'content-type': 'application/json' },
            ...(method === 'PUT' ? { body: JSON.stringify({ path, html }) } : {}) });
          if (method === 'GET' && response.status === 404) return null;
          if (!response.ok) throw Error(`copy ${method} returned ${response.status}`);
          if (method === 'PUT') return null;
          const json = await response.json();
          const copy = json.ok === true ? json.data : json;
          if (typeof copy?.html !== 'string' || typeof copy?.drawn_at !== 'string') throw Error('Invalid kept copy');
          return copy as KeptCopy;
        }),
        new Promise<never>((_, reject) => { timer = setTimeout(() => { controller.abort(); reject(Error(`copy ${method} timed out`)); }, WAIT_MS); }),
      ]);
    } finally { clearTimeout(timer); }
  };
  return {
    host,
    read: () => request('GET'),
    // Schedule everything, including hashing and synchronous fetch errors, off the response path.
    save(html: string): void {
      void Promise.resolve().then(async () => {
        const hash = createHash('sha256').update(html, 'utf8').digest('hex');
        let entry = saves.get(key);
        if (!entry) { entry = { pending: false }; saves.set(key, entry); }
        // Keep only the latest draw while a write is in flight. Never start a
        // second PUT for this key until the first settles: completion order must
        // agree with the successful-hash cache and the database.
        entry.next = { hash, write: () => request('PUT', html) };
        if (entry.pending) return;
        entry.pending = true;
        while (entry.next) {
          const next = entry.next;
          entry.next = undefined;
          if (entry.hash === next.hash) continue;
          try { await next.write(); entry.hash = next.hash; }
          catch (error) { entry.hash = undefined; copyFailure(host, path, error); }
        }
        entry.pending = false;
        // Bound the process optimization, not the durable database copies.
        if (saves.size > 512) for (const [oldKey, old] of saves) {
          if (!old.pending && oldKey !== key) { saves.delete(oldKey); break; }
        }
      }).catch(error => copyFailure(host, path, error));
    },
  };
}
