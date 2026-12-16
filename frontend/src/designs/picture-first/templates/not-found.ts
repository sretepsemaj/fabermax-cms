import { applyHeaderStyles } from '../parts/header/settings.ts';
import { addressLogo, sharedHeader } from '../parts/header/index.ts';
import { sharedFooter, footerDisplay, footerStyles, type FooterOptions } from '../parts/footer/index.ts';
import type { SiteConfig } from '../../../features/siteConfig/core/types.ts';
import type { CmsPage } from '../../../features/pages/core/types.ts';
import { applyOwnLook } from '../parts/look/index.ts';
import type { LookHeader } from '../parts/header/lettering.ts';
import { fromCms } from '../cms.ts';
import { pictureFirst } from '../skin/index.ts';
import { screensCss } from '../screens/screens.ts';
import { resolveScreenMedia } from '../screens/resolve-screen-media.ts';
import { pageContext } from './page-head.ts';

/** Portable missing-address document; no media or page-list I/O.
 * @clause DES-ALL-1, DES-LOOK-1, DES-LOOK-3, DES-PKG-1, DES-PRT-2, DES-SCR-1
 */
export function renderNotFound(input: {
  site: SiteConfig; pages?: CmsPage[]; path: string;
  href?: (path: string) => string; imageUrl?: (path: string) => string;
  footer?: FooterOptions;
  header?: LookHeader;
}): string {
  const translated = fromCms(input.site, input.pages ?? [], [], input.header);
  const site = { ...addressLogo(translated.site, input.imageUrl), ...footerDisplay(input.footer) };
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + footerStyles(site) + `
    .not-found { padding: clamp(24px, 6vw, 80px); overflow-wrap: anywhere; }
    .not-found h1 { font-size: clamp(24px, 4vw, 40px); }
    .not-found a { display: inline-flex; align-items: center; min-height: 44px; text-decoration: underline; }
  `);
  return applyHeaderStyles(applyOwnLook(pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page not found</title><style>${css}</style></head><body class="g-body">${sharedHeader(site, input.path)}<main class="not-found"><h1>Page not found</h1><a href="/">Home</a></main>${sharedFooter(site)}</body></html>`, { href: input.href }), input.site, site.header, input.href), site);
}
