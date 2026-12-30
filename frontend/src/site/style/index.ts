import type { MenuGroup } from '../parts/menu/header-menu.ts';
import type { LookHeader } from '../parts/header/lettering.ts';
import { PICTURE_FIRST_CURVE } from "../motion/curve.ts";
import base from './base.css.ts';
import { sharedHeader, homeHeader } from '../parts/header/index.ts';
import { sharedFooter, homeFooter, type StoredFooter } from '../parts/footer/index.ts';
import Home from './Home.css.ts';
import Media from './Media.css.ts';
import Piece from './Piece.css.ts';
import Content from './Content.css.ts';

/** @clause DES-PKG-1 */
export interface SkinSite {
  name: string;
  tagline: string;
  ownLook?: boolean;
  header?: LookHeader;
  menu?: readonly MenuGroup[];
  nav: readonly { label: string; path: string }[];
  /** The site's logo, shown in place of the name in every header. */
  logo?: { src: string; alt: string };
  /** False when the site's footer settings hide the written name. */
  footerName?: boolean;
  footer?: StoredFooter;
}

/** @clause DES-ORG-2, DES-PKG-1 */
export const pictureFirst = {
  curve: PICTURE_FIRST_CURVE,
  /** @clause DES-PKG-1*/
  tokens: {
    colors: {
      light: { wall: '#fbfbf9', ink: '#1f1e1c', muted: '#6b6862', line: '#e4e2dc', chip: '#f1efea', frame: '#1f1e1c' },
    },
    fonts: { display: '"Iowan Old Style", Georgia, serif', ui: '"Avenir Next", "Segoe UI", system-ui, sans-serif' },
  },
  symbols: [],
  sharedHeader, sharedFooter, homeHeader, homeFooter,
  styles: {
    base, Home, Media, Content, Piece,
  },
};
