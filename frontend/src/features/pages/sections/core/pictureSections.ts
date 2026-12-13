type Section = Record<string, any>;

/** Mirrors designs/picture-first/sections.ts: scenes count parts, contacts count zero. */
export function countPictureSections(sections: Section[]): number {
	return sections.reduce((total, section) => {
		const content = section.content ?? {};
		if (section.type === 'slot_section') {
			const values = content.values ?? {};
			if (section.layout === 'slot_section.picture_scenes') return total + (Array.isArray(values.sections) ? values.sections.length : 0);
			if (section.layout === 'slot_section.feature_split' && values.photo?.path) return total + 1;
		} else if (((section.type === 'content_hero' && ['content_hero.centered', 'content_hero.image_right'].includes(section.layout)) ||
			(section.type === 'image_link_text' && ['image_link_text.image_left', 'image_link_text.image_right'].includes(section.layout))) && content.image?.path) return total + 1;
		return total;
	}, 0);
}

/** Choices reserve capacity even before their required photo is filled in. */
export function pictureChoice(type: string, layout: string): boolean {
	return type === 'slot_section' ? ['slot_section.feature_split', 'slot_section.picture_scenes'].includes(layout) : ['content_hero', 'image_link_text'].includes(type);
}
