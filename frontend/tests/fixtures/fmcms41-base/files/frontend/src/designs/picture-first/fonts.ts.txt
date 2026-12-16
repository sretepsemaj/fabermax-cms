import catalogue from './fonts.json' with { type: 'json' };
import { fontResolver, type LookFont } from './parts/look/fonts.ts';

// The catalogue path is shared with the admin and the backend mirror.
export type { FontFace, LookFont } from './parts/look/fonts.ts';
/** @clause DES-LOOK-2 */
export const lookFonts: readonly LookFont[] = catalogue;
/** @clause DES-LOOK-2 */
export const lookFont = fontResolver(lookFonts);
