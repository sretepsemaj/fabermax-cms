import LeftHero from './LeftHero.astro';
import CenteredHero from './CenteredHero.astro';
import RightHero from './RightHero.astro';

import type { HomeTextAlignment } from '../../schema/types';

export const homeLayoutRegistry = {
	left: LeftHero,
	center: CenteredHero,
	right: RightHero,
} satisfies Record<HomeTextAlignment, typeof CenteredHero>;
