import type { CmsPage } from '../../../admin/pages/core/types.ts';
import { escape } from '../escape.ts';
import { menuLabel, menuOrder } from './index.ts';

export interface MenuLink { label: string; path: string }
export interface MenuGroup extends MenuLink { children: MenuLink[]; collapsedPaths?: string[] }

/**
 * The header's one link of the site's own, when both its words and address are set.
 * @clause DES-HDR-3
 */
export function headerExtraLink(header?: { extra_link_label?: unknown; extra_link_href?: unknown }): MenuLink | undefined {
  const label = typeof header?.extra_link_label === 'string' ? header.extra_link_label.trim() : '';
  const path = typeof header?.extra_link_href === 'string' ? header.extra_link_href.trim() : '';
  return label && path ? { label, path } : undefined;
}

export function menuCurrent(linkPath: string, currentPath?: string): boolean {
  return currentPath === linkPath || currentPath?.startsWith(linkPath + '/') === true;
}

/**
 * Resolve the two public levels, not the full collection/page tree.
 * @clause DES-KEEP-1, DES-MNU-1, DES-MNU-2, DES-PRT-1, DES-SUB-1
 */
export function headerMenu(pages: CmsPage[]): MenuGroup[] {
  const enabled = pages.filter(p => p.published && p.show_in_nav).sort(menuOrder);
  const parents = new Set(enabled.filter(p => p.nav_parent_id == null).map(p => p.id));
  const link = (p: CmsPage) => ({ label: menuLabel(p), path: p.path });
  return enabled.filter(p => !parents.has(p.nav_parent_id!)).map(p => {
    const children = enabled.filter(child => child.nav_parent_id === p.id).map(link);
    return p.show_children_as_dropdown === false && children.length
      ? { ...link(p), children: [], collapsedPaths: children.map(child => child.path) }
      : { ...link(p), children };
  });
}

/**
 * The same ordered list supplies both presentations; the parent is always a link.
 * @clause DES-MNU-2, DES-PRT-1, DES-SUB-1
 */
export function renderMenu(groups: readonly MenuGroup[], path?: string): string {
  const current = (p: string) => menuCurrent(p, path);
  const anchor = (n: MenuLink, ancestor = false, cls = '') => `<a${cls || ancestor || current(n.path) ? ` class="${[cls, (ancestor || current(n.path)) && 'on'].filter(Boolean).join(' ')}"` : ''}${current(n.path) || ancestor ? ` aria-current="${path === n.path ? 'page' : 'location'}"` : ''} href="${escape(n.path)}">${escape(n.label)}</a>`;
  const rows = groups.map((g, i) => {
    const parent = anchor(g, g.children.some(c => current(c.path)) || g.collapsedPaths?.some(current), i === groups.length - 1 ? 'pf-last' : '');
    const children = g.children.map(c => anchor(c)).join('');
    return { desktop: children ? `<div data-pf-menu-group>${parent}<details><summary data-pf-submenu-toggle aria-label="Pages under ${escape(g.label)}">▾</summary></details><div class="pf-submenu">${children}</div></div>` : parent,
      folded: parent + (children ? `<div class="pf-children">${children}</div>` : '') };
  });
  return `<div class="pf-desktop" data-pf-nav-links>${rows.map(r => r.desktop).join('')}</div><details class="menu"><summary>Menu</summary><div class="s-menu" data-pf-nav-links>${rows.map(r => r.folded).join('')}</div></details>`;
}
