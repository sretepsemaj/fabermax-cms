import { homeHeader } from '../../parts/header/index.ts';
import { sharedFooter, homeRowSpace } from '../../parts/footer/index.ts';
import type { MediaPublicItem } from '../../../admin/media/core/types.ts';
import { MappingError, nonblank } from '../../read/page-photos.ts';
import { sitePath } from '../../read/sections.ts';
import { homePhotos } from '../../read/home-photos.ts';
import { pictureFirst, type SkinSite } from '../../style/index.ts';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pageContext, type PageOptions } from '../page-head.ts';
import type { OwnHomeSlide } from './own.ts';

type Door = OwnHomeSlide & { title: string; label: string; href: string };
const escape = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const fail = (): never => { throw new MappingError('Home: invalid door; supply picture, alt, title, button words and a safe site path or https destination', { reasonCode: 'invalid_value' }); };
const object = (v: unknown): v is Record<string, any> => !!v && typeof v === 'object' && !Array.isArray(v);
const keys = (v: Record<string, any>, allowed: string[]) => Object.keys(v).every(k => allowed.includes(k));
function destination(v: unknown): v is string {
  if (sitePath(v)) return true;
  if (typeof v !== 'string' || !/^https:\/\/[^\s\\]+$/i.test(v)) return false;
  try { const u = new URL(v); return !!u.hostname && !u.username && !u.password; } catch { return false; }
}

/** Missing/empty is no selection; a populated malformed selection fails closed.
 * @clause DES-HOM-2
 */
export function homeDoors(values: unknown, media: MediaPublicItem[], imageUrl: (path: string) => string): Door[] | undefined {
  if (!object(values) || !keys(values, ['doors'])) return fail();
  const entries = values.doors;
  if (entries === undefined || (Array.isArray(entries) && entries.length === 0)) return undefined;
  if (!Array.isArray(entries) || entries.length > 4) return fail();
  return entries.map(entry => {
    if (!object(entry) || !keys(entry, ['photo', 'title', 'action']) || !nonblank(entry.title)) return fail();
    const p = entry.photo, a = entry.action;
    if (!object(p) || !keys(p, ['source', 'path', 'alt', 'thumb_path', 'shape', 'link']) || p.source !== 'path' || (p.shape !== undefined && p.shape !== 'natural') || p.link != null || (p.thumb_path !== undefined && typeof p.thumb_path !== 'string')) return fail();
    if (!object(a) || !keys(a, ['label', 'href', 'target_type', 'page_id']) || !nonblank(a.label) || !destination(a.href)) return fail();
    if (a.target_type !== undefined && !['cms_page', 'external_url'].includes(a.target_type)) return fail();
    if (a.page_id != null && (!Number.isInteger(a.page_id) || a.page_id <= 0)) return fail();
    const photo = homePhotos([{ photo: p }], media, 'Home door', imageUrl)[0];
    return { ...photo, title: entry.title, label: a.label, href: a.href };
  });
}

/** Where the doors sit below the header; absent is Same as site. */
export type DoorsPosition = 'centre' | 'low';
/** @clause DES-CRD-7 */
export const doorsPosition = (settings: unknown): DoorsPosition | undefined => {
  const value = object(settings) ? settings.doors_position : undefined;
  return value === 'centre' || value === 'low' ? value : undefined;
};
// Added only when a position is chosen, so Same as site draws byte for byte as before. Where the
// doors fill the first screen (phones) there is no free space and nothing moves.
// Centre: the hidden footer-links row under the doors (homeRowSpace) keeps the footer below the
// first screen but would push centred doors up by half its height. A second hidden copy above the
// doors grows into free space only up to that row's own height (and to nothing on a phone), so the
// doors sit with equal space above their pictures and below their buttons.
const positionCss = `
.h-doors-centre, .h-doors-low { display: flex; flex-direction: column; }
.h-doors-centre > .h-door-list { margin-block: auto; }
.h-doors-centre > .h-doors-lift { flex: 1 1 0; min-height: 0; max-height: max-content; overflow: hidden; }
.h-doors-low > .h-door-list { margin-top: auto; }
`;

/** Isolated static layout, reusing Home chrome without touching its motion or base bytes.
 * @clause DES-CRD-6, DES-CRD-7, DES-FTR-3, DES-HOM-2, DES-HOM-3, DES-PRT-2
 */
export function renderDoorways(site: SkinSite, doors: Door[], options?: PageOptions, position?: DoorsPosition): string {
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Home + `
.h-doors { min-height: 100svh; height: auto; }
.h-door-list { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem; padding: 2rem var(--gx); }
.h-door { min-width: 0; overflow-wrap: anywhere; text-align: center; }
.g-body .h-door h2 a { color: inherit; }
.h-door img { display: block; width: 100%; height: 45svh; object-fit: contain; }
.h-door h2 { font-size: 1.25rem; margin: 1rem 0 .5rem; }
.h-door .g-ask a { display: inline-flex; align-items: center; min-height: 44px; }
@media (--tablet) { .h-door-list { grid-template-columns: repeat(${doors.length}, minmax(0, 1fr)); align-items: start; } }
@media (--sideways) { .h-door-list { grid-template-columns: repeat(${doors.length}, minmax(0, 1fr)); align-items: start; } }
` + (position ? positionCss : ''));
  const items = doors.map(d => `<article class="h-door"><a href="${escape(d.href)}"><img src="${escape(d.src)}" alt="${escape(d.alt)}" width="${d.width}" height="${d.height}"></a><h2><a href="${escape(d.href)}">${escape(d.title)}</a></h2><p class="g-ask"><a href="${escape(d.href)}">${escape(d.label)}</a></p></article>`).join('');
  const rowSpace = homeRowSpace(site);
  const lift = position === 'centre' && rowSpace ? `<div class="h-doors-lift" aria-hidden="true">${rowSpace}</div>` : '';
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(site.name)}</title><style>${css}</style></head><body class="g-body"><div class="h-page h-doors${position ? ` h-doors-${position}` : ''}">${homeHeader(site)}${lift}<main class="h-door-list">${items}</main>${rowSpace}</div>${sharedFooter(site)}</body></html>`, options);
}
