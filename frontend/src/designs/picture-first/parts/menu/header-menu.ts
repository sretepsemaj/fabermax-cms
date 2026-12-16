import type { CmsPage } from '../../../../features/pages/core/types.ts';
import { escape } from '../escape.ts';
import { menuLabel, menuOrder } from './index.ts';

export interface MenuLink { label: string; path: string }
export interface MenuGroup extends MenuLink { children: MenuLink[] }

/**
 * Resolve the two public levels, not the full collection/page tree.
 * @clause DES-MNU-1, DES-MNU-2, DES-PRT-1
 */
export function headerMenu(pages: CmsPage[]): MenuGroup[] {
  const enabled = pages.filter(p => p.published && p.show_in_nav).sort(menuOrder);
  const parents = new Set(enabled.filter(p => p.nav_parent_id == null).map(p => p.id));
  const link = (p: CmsPage) => ({ label: menuLabel(p), path: p.path });
  return enabled.filter(p => !parents.has(p.nav_parent_id!)).map(p => ({
    ...link(p), children: enabled.filter(child => child.nav_parent_id === p.id).map(link),
  }));
}

/**
 * The same ordered list supplies both presentations; the parent is always a link.
 * @clause DES-MNU-2, DES-PRT-1
 */
export function renderMenu(groups: readonly MenuGroup[], path?: string): string {
  const current = (p: string) => path === p || path?.startsWith(p + '/') === true;
  const anchor = (n: MenuLink, ancestor = false, cls = '') => `<a${cls || ancestor || current(n.path) ? ` class="${[cls, (ancestor || current(n.path)) && 'on'].filter(Boolean).join(' ')}"` : ''}${current(n.path) || ancestor ? ` aria-current="${path === n.path ? 'page' : 'location'}"` : ''} href="${escape(n.path)}">${escape(n.label)}</a>`;
  const rows = groups.map((g, i) => {
    const parent = anchor(g, g.children.some(c => current(c.path)), i === groups.length - 1 ? 'pf-last' : '');
    const children = g.children.map(c => anchor(c)).join('');
    return { desktop: children ? `<div data-pf-menu-group>${parent}<details><summary data-pf-submenu-toggle aria-label="Pages under ${escape(g.label)}">▾</summary></details><div class="pf-submenu">${children}</div></div>` : parent,
      folded: parent + (children ? `<div class="pf-children">${children}</div>` : '') };
  });
  return `<div class="pf-desktop" data-pf-nav-links>${rows.map(r => r.desktop).join('')}</div><details class="menu"><summary>Menu</summary><div class="s-menu" data-pf-nav-links>${rows.map(r => r.folded).join('')}</div></details>`;
}
