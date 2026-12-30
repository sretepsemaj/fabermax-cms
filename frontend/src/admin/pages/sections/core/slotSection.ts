// The slot section's place in each sectioned page's section list. Its layouts
// are the built-in ones from the backend (GET /admin/v1/slot-layouts), which
// anyone may add, and "custom", which only operators write.
import type { PageSection, PageSectionDefinition, PageSectionLayoutDefinition } from './types';

export const SLOT_SECTION_TYPE = 'slot_section';

const STARTER_LAYOUT = `<section class="starter">
  <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
  <div class="fm-prose" data-slot="body" data-kind="rich_text"></div>
</section>`;

const STARTER_CSS = `:scope { padding-block: var(--site-space-6); }
.starter { display: grid; gap: var(--site-space-3); max-width: var(--site-container-width); margin-inline: auto; padding-inline: var(--site-space-page-gutter); }`;

export const slotSectionDefinition: PageSectionDefinition = {
	type: SLOT_SECTION_TYPE,
	label: 'Ready-made layout',
	description: 'A designed section: pick a layout, then fill in its words, photos and links.',
	defaultLayout: 'slot_section.custom',
	layouts: [{ key: 'slot_section.custom', label: 'Custom', description: 'The layout written for this section.' }],
	defaultContent: () => ({
		source: STARTER_LAYOUT,
		css: STARTER_CSS,
		values: {},
		// The starter's slots, so its fields show before the first save.
		slots: [{ name: 'title', kind: 'text' }, { name: 'body', kind: 'rich_text' }],
	}),
	summarize(section: PageSection): string {
		const values = (section.content.values ?? {}) as Record<string, unknown>;
		const first = Object.values(values).find((value) => typeof value === 'string' && value.trim());
		return typeof first === 'string' ? first.trim() : 'Custom layout';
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

/** The slot section entry with these built-in layouts, and "custom" for operators. */
export function slotSectionWithLayouts(builtins: SlotLayoutChoice[], canEditLayouts: boolean): PageSectionDefinition {
	const layouts: PageSectionLayoutDefinition[] = builtins.map((layout) => ({ key: layout.key, label: layout.label, description: layout.description }));
	if (canEditLayouts || builtins.length === 0) layouts.push(...slotSectionDefinition.layouts);
	return { ...slotSectionDefinition, layouts, defaultLayout: layouts[0]?.key ?? slotSectionDefinition.defaultLayout };
}
