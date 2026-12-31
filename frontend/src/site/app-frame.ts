import { applyHeaderStyles } from './parts/header/settings.ts';
import { addressLogo, sharedHeader } from './parts/header/index.ts';
import { sharedFooter, footerDisplay, footerStyles, type FooterOptions } from './parts/footer/index.ts';
import { applyOwnLook } from './parts/look/index.ts';
import type { LookHeader } from './parts/header/lettering.ts';
import type { SiteConfig } from '../admin/site-settings/core/types.ts';
import type { CmsPage } from '../admin/pages/core/types.ts';
import { fromCms } from './read/cms.ts';
import { pictureFirst } from './style/index.ts';
import { screensCss } from './screens/screens.ts';
import { resolveScreenMedia } from './screens/resolve-screen-media.ts';
import { pageContext } from './page-kinds/page-head.ts';

/** The FaberMax site's header and footer, cut to wrap an app screen's own main. */
export interface AppFrame {
  /** Stylesheets for the head: the site's base, footer, header and own look. */
  head: string;
  /** Goes on the body, as on every site page. */
  bodyClass: 'g-body';
  /** The site's header, drawn before the screen's main. */
  before: string;
  /** The site's footer, drawn after it. */
  after: string;
}

const MAIN = '<!--app-frame-main-->';

/**
 * Draw the FaberMax site's own header and footer, with the same parts and look
 * as its pages, around a screen the app draws itself (login, signup). The first
 * of `current` that the menu links to shows as the current page.
 * Throws when the settings cannot be drawn; the caller falls back (DES-APP-3).
 * @clause DES-APP-1
 */
export function renderAppFrame(input: {
  site: SiteConfig; pages?: CmsPage[]; current: readonly string[];
  href?: (path: string) => string; imageUrl?: (path: string) => string;
  footer?: FooterOptions;
  header?: LookHeader;
}): AppFrame {
  const translated = fromCms(input.site, input.pages ?? [], [], input.header);
  const site = { ...addressLogo(translated.site, input.imageUrl), ...footerDisplay(input.footer) };
  const links = [...site.nav.map(n => n.path), ...(site.menu ?? []).flatMap(g => [g.path, ...g.children.map(c => c.path)])];
  const current = input.current.find(path => links.includes(path)) ?? input.current[0];
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + footerStyles(site));
  const html = applyHeaderStyles(applyOwnLook(pageContext(`<!doctype html><html><head><style>${css}</style></head><body class="g-body">${sharedHeader(site, current)}${MAIN}${sharedFooter(site)}</body></html>`, { href: input.href }), input.site, site.header, input.href), site);
  const head = /<head>([\s\S]*)<\/head><body class="g-body">([\s\S]*)<\/body><\/html>$/.exec(html);
  const parts = head?.[2].split(MAIN);
  if (!head || parts?.length !== 2) throw Error('App frame: unexpected site document');
  return { head: head[1], bodyClass: 'g-body', before: parts[0], after: parts[1] };
}
