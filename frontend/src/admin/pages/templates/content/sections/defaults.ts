import { PAGE_SECTIONS_SCHEMA, type PageSectionAction, type PageSectionImage, type PageSectionsContent } from '../../../sections/core/types';
import { createPageSectionId } from '../../../sections/core/normalize';

export function defaultContentSectionAction(label = '', href = ''): PageSectionAction {
	return { label, target_type: 'external_url', page_id: null, href };
}

export function defaultContentSectionImage(): PageSectionImage {
	return { source: 'path', path: '', alt: '', shape: 'natural', link: defaultContentSectionAction('', '') };
}

export function defaultContentHeroContent(): Record<string, unknown> {
	return {
		eyebrow: '',
		headline: 'Page heading',
		body: '',
		image: defaultContentSectionImage(),
		primary_action: defaultContentSectionAction('', ''),
	};
}

export function defaultRichTextContent(): Record<string, unknown> {
	return {
		heading: '',
		body: '',
	};
}

export function defaultContentImageLinkTextContent(): Record<string, unknown> {
	return {
		heading: '',
		body: '',
		image: defaultContentSectionImage(),
	};
}

export function createDefaultContentSectionsContent(): PageSectionsContent {
	return {
		schema: PAGE_SECTIONS_SCHEMA,
		sections: [
			{ id: createPageSectionId(), type: 'content_hero', layout: 'content_hero.centered', content: defaultContentHeroContent() },
			{ id: createPageSectionId(), type: 'rich_text', layout: 'rich_text.default', content: defaultRichTextContent() },
		],
	};
}
