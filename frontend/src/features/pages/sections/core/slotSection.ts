// The slot section's place in each sectioned page's section list. Adding one
// starts from a small layout; only operators see it in the "add section" list.
import type { PageSection, PageSectionDefinition } from './types';

export const SLOT_SECTION_TYPE = 'slot_section';

const STARTER_LAYOUT = `<section class="starter">
  <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
  <div class="fm-prose" data-slot="body" data-kind="rich_text"></div>
</section>`;

const STARTER_CSS = `:scope { padding-block: var(--site-space-6); }
.starter { display: grid; gap: var(--site-space-3); max-width: var(--site-container-width); margin-inline: auto; padding-inline: var(--site-space-page-gutter); }`;

export const slotSectionDefinition: PageSectionDefinition = {
	type: SLOT_SECTION_TYPE,
	label: 'Custom layout',
	description: 'A layout written in HTML with slots; its words and photos are filled in like any section.',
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
