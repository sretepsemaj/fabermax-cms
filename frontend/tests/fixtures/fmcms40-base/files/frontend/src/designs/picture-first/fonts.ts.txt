import catalogue from './fonts.json' with { type: 'json' };

export interface FontFace { path: string; format: string; weight: string; source: string; style?: string; unicodeRange?: string }
export interface LookFont { key: string; label: string; stack: string; category: string; aliases?: string[]; family?: string; faces?: FontFace[]; license?: string; source?: string }
/**
 * The sole editable font list is fonts.json.
 * @clause DES-LOOK-2
 */
export const lookFonts: readonly LookFont[] = catalogue;
const normalize = (value: string) => value.replace(/["']/g, '').trim().toLowerCase().replace(/\s+/g, ' ');
/** @clause DES-LOOK-2 */
export function lookFont(value: unknown): LookFont | undefined {
  if (typeof value !== 'string' || !value.trim()) return undefined;
  const name = normalize(value);
  return lookFonts.find(font => [font.key, font.label, font.stack, font.family, font.stack.split(',')[0], ...(font.aliases ?? [])].some(alias => alias && normalize(alias) === name));
}
