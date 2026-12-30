import type { CmsPage } from '../../../features/pages/core/types.ts';
import { nonblank } from '../../read/page-photos.ts';
import { escape } from '../escape.ts';

/** @clause DES-SUB-1 */
export interface ContentNavigation { label: string; path: string; current: boolean }
export const menuOrder = (a: CmsPage, b: CmsPage) => (a.nav_order ?? Infinity) - (b.nav_order ?? Infinity) || a.id - b.id;
export const menuLabel = (page: CmsPage): string => nonblank(page.nav_label) ? page.nav_label : page.title;

/** @clause DES-CMS-1, DES-PKG-1, DES-PRT-1 */
export function topLevelLinks(pages: CmsPage[]): { label: string; path: string }[] {
  return pages.filter(page => page.published && page.show_in_nav && page.nav_parent_id == null).sort(menuOrder)
    .map(page => ({ label: menuLabel(page), path: page.path }));
}

/** @clause DES-PRT-1 */
export function homeFallback(pages: CmsPage[]): CmsPage | undefined {
  return [...pages].sort(menuOrder).find(page => page.template === 'media' && page.nav_parent_id == null);
}

export const isGalleryChild = (child: CmsPage, parent: CmsPage): boolean =>
  child.published && child.template === 'media' && child.nav_parent_id === parent.id;

/** @clause DES-PRT-1 */
export function galleryChildren(pages: CmsPage[], parent: CmsPage): CmsPage[] {
  return pages.filter(child => isGalleryChild(child, parent)).sort(menuOrder);
}

/** @clause DES-PRT-1, DES-SUB-1 */
export function relatedPages(pages: CmsPage[], page: CmsPage): { navigation?: ContentNavigation[] } {
  const parent = pages.find(candidate => candidate.id === page.nav_parent_id) ?? page;
  const children = pages.filter(child => child.nav_parent_id === parent.id && child.published && child.show_in_nav).sort(menuOrder);
  return children.length ? { navigation: [parent, ...children].map(entry => ({
    label: menuLabel(entry), path: entry.path, current: entry.id === page.id,
  })) } : {};
}

/** @clause DES-PRT-1, DES-SUB-1 */
export function renderContentNavigation(entries: ContentNavigation[] | undefined): string {
  if (entries === undefined) return '';
  if (!Array.isArray(entries)) throw Error('Content: invalid navigation');
  const text = (v: unknown, field: string) => { if (!nonblank(v)) throw Error(`Content: invalid navigation.${field}`); return escape(v); };
  return `<nav class="c-navigation" aria-label="Related pages">${entries.map((entry, i) => {
    if (!entry || typeof entry !== 'object' || Array.isArray(entry)) throw Error(`Content: invalid navigation[${i}]`);
    if (typeof entry.current !== 'boolean') throw Error('Content: invalid navigation.current');
    return `<a href="${text(entry.path, 'path')}"${entry.current ? ' aria-current="page"' : ''}>${text(entry.label, 'label')}</a>`;
  }).join('')}</nav>`;
}
