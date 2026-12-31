import { slotSectionDefinition } from '../../../sections/core/slotSection';
import type { PageSectionRegistry } from '../../../sections/core/types';

/** Only slot sections Picture First draws can be added or edited (DES-ONE-5). */
export const contactSectionRegistry: PageSectionRegistry = { slot_section: slotSectionDefinition };
