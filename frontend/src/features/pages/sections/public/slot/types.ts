// A slot section as the backend stores it: the compiled layout tree, the CSS
// already checked and scoped to the section, and the values in its slots.

export type SlotKind = 'text' | 'rich_text' | 'image' | 'link' | 'list' | 'collection';

export type SlotNode = {
	tag: string;
	classes: string[];
	slot?: { name: string; kind: SlotKind };
	aria_hidden?: boolean;
	children: SlotNode[];
};

// width: the picture's stored width when known (a collection's pieces), for its srcset.
export type SlotImage = { path: string; alt: string; width?: number | null; link?: SlotLink | null };
export type SlotLink = { label: string; href: string };
export type SlotValues = Record<string, unknown>;

// The tags the backend emits, including an opt-in page title (h1).
// Anything else in a tree is skipped, not drawn.
export const SLOT_TAGS = new Set([
	'section', 'div', 'header', 'footer', 'article', 'aside', 'figure', 'figcaption', 'blockquote', 'ul', 'ol', 'li',
	'details', 'summary',
	'h1', 'h2', 'h3', 'h4', 'p', 'span', 'strong', 'em', 'img', 'hr', 'br', 'a',
]);
