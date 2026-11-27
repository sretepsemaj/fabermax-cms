import { safeAddress } from '../templates/content/story.ts';
import { gzipSync } from 'node:zlib';

const decode = (s: string) => s.replace(/&(?:amp|quot|apos|lt|gt|#(\d+)|#x([\da-f]+));/gi, (m, d, h) => d || h ? String.fromCodePoint(parseInt(d || h, h ? 16 : 10)) : ({'&amp;':'&','&quot;':'"','&apos;':"'",'&lt;':'<','&gt;':'>'}[m] ?? m));
const attributes = (s: string) => {
  const result: Record<string, string> = {};
  for (const m of s.matchAll(/([^\s=<>]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/g)) result[m[1].toLowerCase()] = decode(m[2] ?? m[3] ?? m[4]);
  return result;
};
/** Bounded generated-markup checker; see README for syntax and gzip convention.
 * @clause GEN-OUT-1, GEN-OUT-3, GEN-OUT-4
 */
export async function checkOutput(html: string, page: string, resource: (url: string) => Promise<string>, options: { allowExternalLinks?: boolean } = {}): Promise<void> {
  const fail = (rule: string, message: string): never => { throw new Error(`${page}: ${rule}: ${message}`); };
  const local = (url: string) => { if (options.allowExternalLinks && /[\x00-\x20\x7f\\]/.test(url)) fail('GEN-OUT-4', `Unsafe URL ${url}`); if (/^(?:[a-z][a-z\d+.-]*:|[\\/]{2})/i.test(url.trim())) fail('GEN-OUT-4', `Off-site URL ${url}`); };
  const css = (text: string) => { if (options.allowExternalLinks) for (const m of text.matchAll(/@import\s+["']([^"']+)["']/gi)) local(m[1]); for (const m of text.matchAll(/url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)/gi)) local(m[1] ?? m[2] ?? m[3]); };
  let jsBytes = 0, cssBytes = 0;
  const size = (text: string) => gzipSync(text).length;
  for (const m of html.matchAll(/<(script|style)\b(?:[^>"']|"[^"]*"|'[^']*')*>([\s\S]*?)<\/\1\s*>/gi)) {
    if (m[1].toLowerCase() === 'script') jsBytes += size(m[2]);
    else { css(m[2]); cssBytes += size(m[2]); }
  }
  const markup = html.replace(/<(script|style)\b((?:[^>"']|"[^"]*"|'[^']*')*)>[\s\S]*?<\/\1\s*>/gi, '<$1$2>');
  for (const m of markup.matchAll(/<([a-z][\w-]*)\b((?:[^>"']|"[^"]*"|'[^']*')*)>/gi)) {
    const tag = m[1].toLowerCase(), a = attributes(m[2]);
    if (options.allowExternalLinks && tag === 'a' && a.href !== undefined && /[\x00-\x20\x7f\\]/.test(a.href)) fail('GEN-OUT-4', `Unsafe anchor ${a.href}`);
    for (const key of ['src', 'href']) if (a[key] !== undefined && !(options.allowExternalLinks && tag === 'a' && key === 'href' && safeAddress(a[key]))) local(a[key]);
    if (options.allowExternalLinks) {
      for (const key of ['poster', 'data', 'background']) if (a[key] !== undefined) local(a[key]);
      if (a.srcset !== undefined) for (const candidate of a.srcset.split(',')) local(candidate.trim().split(/\s+/)[0]);
    }
    if (tag === 'img' || tag === 'video') for (const key of ['width','height']) if (!/^\d+(?:\.\d+)?$/.test(a[key] ?? '') || Number(a[key]) <= 0) fail('GEN-OUT-1', `${tag} requires positive ${key}`);
    if (a.style !== undefined) { css(a.style); cssBytes += size(a.style); }
    if (tag === 'script' && a.src) jsBytes += size(await resource(a.src));
    if (tag === 'link' && a.rel?.toLowerCase().split(/\s+/).includes('stylesheet') && a.href) { const text = await resource(a.href); css(text); cssBytes += size(text); }
  }
  if (jsBytes > 4096 || cssBytes > 16384) fail('GEN-OUT-3', `gzip budget exceeded: JavaScript ${jsBytes}/4096, CSS ${cssBytes}/16384 bytes`);
}
