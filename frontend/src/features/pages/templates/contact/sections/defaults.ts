import { PAGE_SECTIONS_SCHEMA, type PageSectionsContent } from '../../../sections/core/types';
import { createPageSectionId } from '../../../sections/core/normalize';

export function defaultContactIntroContent(): Record<string, unknown> {
	return {
		eyebrow: '',
		heading: 'Contact',
		body: '',
	};
}

export function defaultContactDetailsContent(): Record<string, unknown> {
	return {
		email: '',
		phone: '',
		location: '',
	};
}

export function createDefaultContactSectionsContent(): PageSectionsContent {
	return {
		schema: PAGE_SECTIONS_SCHEMA,
		sections: [
			{ id: createPageSectionId(), type: 'contact_intro', layout: 'contact_intro.center', content: defaultContactIntroContent() },
			{ id: createPageSectionId(), type: 'contact_details', layout: 'contact_details.center', content: defaultContactDetailsContent() },
		],
	};
}
