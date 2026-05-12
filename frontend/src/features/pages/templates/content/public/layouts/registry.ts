import CenteredSection from './CenteredSection.astro';
import ImageLeftSection from './ImageLeftSection.astro';
import ImageRightSection from './ImageRightSection.astro';

import type { SectionLayout } from '../../layouts';

export const contentSectionLayoutRegistry = {
	centered: CenteredSection,
	'image-left': ImageLeftSection,
	'image-right': ImageRightSection,
} satisfies Record<SectionLayout, typeof CenteredSection>;
