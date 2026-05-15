import ContactLeft from './ContactLeft.astro';
import ContactCenter from './ContactCenter.astro';
import ContactRight from './ContactRight.astro';

import type { ContactSectionLayout } from '../../schema/types';

type ContactLayoutComponent = (typeof ContactLeft) | (typeof ContactCenter) | (typeof ContactRight);

export const contactSectionLayoutRegistry = {
	left: ContactLeft,
	center: ContactCenter,
	right: ContactRight,
} satisfies Record<ContactSectionLayout, ContactLayoutComponent>;
