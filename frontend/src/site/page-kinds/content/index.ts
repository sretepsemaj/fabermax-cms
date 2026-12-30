import type { ContentNavigation } from '../../parts/menu/index.ts';
export { renderContentContact } from './contact.ts';
export { renderContentStory } from './story.ts';
import { defineTemplate } from '../template-contract.ts';
import { SCREENS } from '../../screens/screens.ts';

/** Exactly one destination: site path, address, or library document ID. */
export type Link = { label: string } & (
  | { path: string; address?: never; document?: never }
  | { address: string; path?: never; document?: never }
  | { document: string; path?: never; address?: never }
);
/**
 * Short body preferred (long imported prose is preserved), library image ID; alternating sides.
 * @clause DES-CRD-3, DES-CRD-4, DES-TPL-4
 */
export type StorySection = {
  heading?: string; body: string; image: string; link?: Link;
  picture_size?: 'half' | 'larger';
  picture_side?: 'left' | 'right';
  words_align?: 'left' | 'center';
  words_size?: 'smaller' | 'normal' | 'larger';
  words_color?: string;
} & (
  | { number: number; eyebrow?: never }
  | { eyebrow: string; number?: never }
);
/** Any number follow pictures as plain scrolling text, without the picture curve. */
export type TextSection =
  | { kind: 'text'; heading?: string; body: string }
  | { kind: 'questions'; questions: { question: string; answer: string }[] }
  | { kind: 'links'; title: string; intro?: string; links: Link[] }
  | ContactSection;
/** Optional saved contact fields, in the page's section order.
 * @clause DES-CON-2
 */
export interface ContactSection {
  kind: 'contact';
  title?: string; name?: string; intro?: string; image?: string;
  email?: Link; phone?: Link; address?: string; hours?: string;
  reach_label?: string; address_label?: string; hours_label?: string;
  socials?: Link[]; action?: Link;
}
/**
 * Title-local parent and children in menu order.
 * @clause DES-SUB-1
 */
export type { ContentNavigation } from '../../parts/menu/index.ts';
/** @clause DES-TTL-1 */
export interface ContentStoryContent {
  show_page_header?: boolean;
  picture_split?: 'picture_larger' | 'half';
  navigation?: ContentNavigation[];
  title: string;
  intro?: string;
  /** Zero to four picture sections; the renderer enforces length, not the shallow declaration. */
  sections: StorySection[];
  textSections?: TextSection[];
  /** CMS contact interleaving only; other picture/text ordering rules stay unchanged. */
  order?: { kind: 'picture' | 'text'; index: number }[];
}
export interface ContactDetail { label: string; text: string }
export interface ContentContactContent {
  navigation?: ContentNavigation[];
  title: string;
  intro?: string;
  /** Library image ID. */
  image: string;
  details: ContactDetail[];
  /** Required mailto address, not an optional form alternative. */
  emailLink: string;
  textSections?: TextSection[];
}

/**
 * Declaration only.
 */
export const contentStoryTemplate = defineTemplate({
  name: 'Content', view: 'story', driver: 'scroll', allowsGrid: false,
  slots: { title: { type: 'string', required: true }, intro: { type: 'string', required: false }, sections: { type: 'array', required: true }, navigation: { type: 'array', required: false }, textSections: { type: 'array', required: false } },
  layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-content-story'])),
});

/**
 * Declaration only.
 */
export const contentContactTemplate = defineTemplate({
  name: 'Content', view: 'contact', driver: 'scroll', allowsGrid: false,
  slots: { title: { type: 'string', required: true }, intro: { type: 'string', required: false }, image: { type: 'string', required: true }, details: { type: 'array', required: true }, emailLink: { type: 'string', required: true }, navigation: { type: 'array', required: false }, textSections: { type: 'array', required: false } },
  layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-content-contact'])),
});
