// The slot section's place in each sectioned page's section list. Its layouts
// are the built-in ones from the backend (GET /admin/v1/slot-layouts): the
// layouts Picture First draws. There are no hand-written layouts. @clause DES-ONE-7
import type { PageSection, PageSectionDefinition, PageSectionLayoutDefinition } from './types';

export const SLOT_SECTION_TYPE = 'slot_section';

export const slotSectionDefinition: PageSectionDefinition = {
	type: SLOT_SECTION_TYPE,
	label: 'Ready-made layout',
	description: 'A designed section: pick a layout, then fill in its words, photos and links.',
	defaultLayout: '',
	layouts: [],
	defaultContent: () => ({ values: {} }),
	summarize(section: PageSection): string {
		const values = (section.content.values ?? {}) as Record<string, unknown>;
		const first = Object.values(values).find((value) => typeof value === 'string' && value.trim());
		return typeof first === 'string' ? first.trim() : 'Ready-made layout';
	},
};

export type SlotLayoutChoice = {
	key: string;
	label: string;
	description: string;
	source: string;
	css: string;
	slots: unknown[];
	// Its looks (the first is the default), and per slot a hint and sample text for the form.
	variants?: { key: string; label: string; mood?: string }[];
	hints?: Record<string, string>;
	examples?: Record<string, string>;
	// Its card (template-library.md, page-builder.md): what it does, where it belongs, when to use
	// it, what its fields are called, and what one item of each list is called.
	job?: string;
	page_kinds?: string[];
	use_when?: string;
	labels?: Record<string, string>;
	item_names?: Record<string, string>;
	// One of the ten scenes every Style is built from (backend app/cms/scenes.py).
	scene?: boolean;
};

/** The slot section entry with these built-in layouts. */
export function slotSectionWithLayouts(builtins: SlotLayoutChoice[]): PageSectionDefinition {
	const layouts: PageSectionLayoutDefinition[] = builtins.map((layout) => ({ key: layout.key, label: layout.label, description: layout.description }));
	return { ...slotSectionDefinition, layouts, defaultLayout: layouts[0]?.key ?? '' };
}
