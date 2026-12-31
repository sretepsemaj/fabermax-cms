type Section = Record<string, any>;

/** Mirrors site/read/sections.ts: scenes count parts, contacts and older section types count zero. */
export function countPictureSections(sections: Section[]): number {
	return sections.reduce((total, section) => {
		const content = section.content ?? {};
		if (section.type === 'slot_section') {
			const values = content.values ?? {};
			if (section.layout === 'slot_section.picture_scenes') return total + (Array.isArray(values.sections) ? values.sections.length : 0);
			if (section.layout === 'slot_section.feature_split' && values.photo?.path) return total + 1;
		}
		return total;
	}, 0);
}

/** Choices reserve capacity even before their required photo is filled in. */
export function pictureChoice(type: string, layout: string): boolean {
	return type === 'slot_section' && ['slot_section.feature_split', 'slot_section.picture_scenes'].includes(layout);
}
