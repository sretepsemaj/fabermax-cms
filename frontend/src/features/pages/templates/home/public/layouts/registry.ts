import HomeLeft from './HomeLeft.astro';
import HomeCenter from './HomeCenter.astro';
import HomeRight from './HomeRight.astro';

import type { HomeTextAlignment } from '../../schema/types';

export const homeLayoutRegistry = {
	left: HomeLeft,
	center: HomeCenter,
	right: HomeRight,
} satisfies Record<HomeTextAlignment, typeof HomeCenter>;
