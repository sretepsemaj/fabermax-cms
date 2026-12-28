export interface FontFace { path: string; format: string; weight: string; source: string; style?: string; unicodeRange?: string }
export interface LookFont { key: string; label: string; stack: string; category: string; aliases?: string[]; family?: string; faces?: FontFace[]; license?: string; source?: string }
const normalize = (value: string) => value.replace(/["']/g, '').trim().toLowerCase().replace(/\s+/g, ' ');
/** @clause DES-LOOK-2 */
export const fontResolver = (catalogue: readonly LookFont[]) => (value: unknown): LookFont | undefined => {
  if (typeof value !== 'string' || !value.trim()) return undefined;
  const name = normalize(value);
  return catalogue.find(font => [font.key, font.label, font.stack, font.family, font.stack.split(',')[0], ...(font.aliases ?? [])].some(alias => alias && normalize(alias) === name));
};
