import { homeHeader } from '../../parts/header/index.ts';
import { sharedFooter, homeRowSpace } from '../../parts/footer/index.ts';
import { pageContext, type PageOptions } from '../page-head.ts';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../style/index.ts';
import { ownClockScript } from '../../motion/own-clock.ts';

/** Own photos deliberately carry neither piece identity nor inherited captions.
 * @clause DES-HOM-1
 */
export interface OwnHomeSlide { src: string; alt: string; width: number; height: number; title?: string; label?: string }
export interface OwnHomeContent { ownPictures: readonly OwnHomeSlide[]; homeLinkLabel: string; homeLinkPath: string }
const escape = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

/** Conditional styles leave every Featured document byte untouched.
 */
const ownStyles = `
.h-own .h-stage { grid-template-rows: minmax(0, 1fr) auto; align-content: stretch; }
.h-own .h-pictures, .h-own .h-picture { min-height: 0; height: 100%; width: 100%; }
.h-own .h-picture { align-items: center; }
.h-own .h-picture img { max-height: 100%; max-width: 100%; }
.h-own .g-words { opacity: 1; transform: none; }
.h-details { display: grid; gap: .3rem; opacity: var(--words, 1); }
.h-details[hidden] { display: none; }
.h-next { display: none; font: inherit; color: inherit; background: var(--wall); border: 1px solid var(--line); min-height: 44px; cursor: pointer; }
@media (--sideways) { .h-own .h-stage { grid-template-rows: minmax(0, 1fr); } }
@media (prefers-reduced-motion: reduce) { .h-details { opacity: 1; } .h-ready .h-next { display: block; } }
`;

/** Own-only renderer; the Featured contract and serialized clock remain unchanged.
 * @clause DES-FTR-3, DES-HOM-1, DES-MOT-1, DES-PRT-2
 */
export function renderOwnHome(site: SkinSite, content: OwnHomeContent, options?: PageOptions): string {
  const fail = (field: string): never => { throw new Error(`Home: invalid ${field}`); };
  for (const key of Reflect.ownKeys(content)) if (!['ownPictures', 'homeLinkLabel', 'homeLinkPath'].includes(String(key))) fail(String(key));
  if (typeof content.homeLinkLabel !== 'string' || !content.homeLinkLabel.trim()) fail('homeLinkLabel');
  const path = content.homeLinkPath;
  if (typeof path !== 'string' || !/^\/(?:[A-Za-z0-9._~-]+(?:\/[A-Za-z0-9._~-]+)*\/?)?$/.test(path) || path.split('/').some(s => s === '.' || s === '..')) fail('homeLinkPath');
  if (!Array.isArray(content.ownPictures) || !content.ownPictures.length || content.ownPictures.length > 12) fail('ownPictures');
  const slides = Array.from(content.ownPictures, (s, i) => {
    if (!s || typeof s !== 'object') return fail(`ownPictures[${i}]`);
    for (const k of ['src', 'alt'] as const) if (typeof s[k] !== 'string' || !s[k].trim()) fail(`ownPictures[${i}].${k}`);
    for (const k of ['width', 'height'] as const) if (!Number.isInteger(s[k]) || s[k] <= 0) fail(`ownPictures[${i}].${k}`);
    for (const k of ['title', 'label'] as const) if (s[k] !== undefined && typeof s[k] !== 'string') fail(`ownPictures[${i}].${k}`);
    return { src: s.src, alt: s.alt, width: s.width, height: s.height, ...(s.title?.trim() ? { title: s.title } : {}), ...(s.label?.trim() ? { label: s.label } : {}) };
  });
  const first = slides[0];
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Home + ownStyles);
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(site.name)}</title><style>${css}</style></head><body class="g-body"><div class="h-page h-own">${homeHeader(site)}<section class="g-stage h-stage" data-slides="${escape(JSON.stringify(slides))}"><div class="h-pictures">${[0,1].map(i => `<figure class="g-photo h-picture${i ? ' h-second' : ''}"><img src="${escape(first.src)}" alt="${escape(first.alt)}" width="${first.width}" height="${first.height}"></figure>`).join('')}</div><div class="g-words"><div class="h-details"${!first.label && !first.title ? ' hidden' : ''}>${first.label ? `<p class="g-eyebrow">${escape(first.label)}</p>` : ''}${first.title ? `<h2>${escape(first.title)}</h2>` : ''}</div><p class="g-ask"><a href="${escape(path)}">${escape(content.homeLinkLabel)}</a></p><div class="h-dots" aria-hidden="true">${slides.map((_, i) => `<i${i === 0 ? ' class="on"' : ''}></i>`).join('')}</div><button class="h-next" type="button">Next picture</button></div></section>${homeRowSpace(site)}</div>${sharedFooter(site)}<script>${ownClockScript()}</script></body></html>`, options);
}
