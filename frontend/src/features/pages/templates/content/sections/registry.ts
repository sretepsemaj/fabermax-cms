import { slotSectionDefinition } from '../../../sections/core/slotSection';
import type { PageSection, PageSectionRegistry } from '../../../sections/core/types';
import { defaultContentHeroContent, defaultContentImageLinkTextContent, defaultRichTextContent } from './defaults';

function text(value: unknown): string {
	return typeof value === 'string' ? value.trim() : '';
}

export const contentSectionRegistry: PageSectionRegistry = {
	content_hero: {
		type: 'content_hero',
		label: 'Content Hero',
		description: 'A page introduction with optional supporting image and action.',
		defaultLayout: 'content_hero.centered',
		layouts: [
			{ key: 'content_hero.centered', label: 'Centered', description: 'Centered introductory copy.' },
			{ key: 'content_hero.image_right', label: 'Image right', description: 'Intro copy beside a supporting image.' },
		],
		defaultContent: defaultContentHeroContent,
		summarize(section: PageSection): string {
			return text(section.content.headline) || text(section.content.body) || 'Content hero section';
		},
	},
	rich_text: {
		type: 'rich_text',
		label: 'Rich Text',
		description: 'A focused heading and body text block.',
		defaultLayout: 'rich_text.default',
		layouts: [
			{ key: 'rich_text.default', label: 'Default', description: 'Readable text width.' },
		],
		defaultContent: defaultRichTextContent,
		summarize(section: PageSection): string {
			return text(section.content.heading) || text(section.content.body) || 'Rich text section';
		},
	},
	image_link_text: {
		type: 'image_link_text',
		label: 'Image + Link + Text',
		description: 'A supporting image that can link to another CMS page, paired with text.',
		defaultLayout: 'image_link_text.image_left',
		layouts: [
			{ key: 'image_link_text.image_left', label: 'Image left', description: 'Image beside text.' },
			{ key: 'image_link_text.image_right', label: 'Image right', description: 'Text beside image.' },
		],
		defaultContent: defaultContentImageLinkTextContent,
		summarize(section: PageSection): string {
			return text(section.content.heading) || text(section.content.body) || 'Image, link, and text section';
		},
	},
	slot_section: slotSectionDefinition,
};
