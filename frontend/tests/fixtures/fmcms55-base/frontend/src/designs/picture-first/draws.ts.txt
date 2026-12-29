import description from './draws.json' with { type: 'json' };

export type DrawFields = { [key: string]: DrawNode };
export type DrawNode = boolean | string | DrawFields | DrawNode[];
/** Shared compatibility and new-write capabilities; never project public renderer input.
 * @clause DES-ALL-3
 */
export const pictureFirstDraws = description;
export const renderingLayouts: Record<string, string[]> = description.rendering.layouts;
export const renderingFields: Record<string, string[]> = description.rendering.fields;

/**
 * New-write fields, distinct from the renderer's legacy acceptance.
 * @clause DES-ALL-3, DES-HOM-2, DES-SET-4
 */
export function sectionDraws(template: string, type: string, layout: string, values: Record<string, any> = {}): DrawFields | undefined {
  if (template === 'home') return type === 'slot_section' ? (description.write.home as Record<string, DrawFields>)[layout] : undefined;
  if (!['content', 'contact'].includes(template) || !renderingLayouts[type]?.some(key => layout === `${type}.${key}`)) return undefined;
  const fields = { ...(description.write.story as Record<string, DrawFields>)[type === 'slot_section' ? layout : type] };
  const condition = (description.write.conditions.picturedFields as Record<string, {image: string; fields: string[]}>)[type];
  if (condition && !values[condition.image]?.path) for (const key of condition.fields) delete fields[key];
  return fields;
}

export function expandDrawNode(node: DrawNode): DrawNode {
  if (node === 'image') return description.transport.image;
  if (node === 'link' || node === 'siteLink') return description.transport.link;
  return node;
}
/**
 * Recursive write projection for admin content only.
 * @clause DES-ALL-3
 */
export function projectDrawn(value: any, node: DrawNode): any {
  if (node === 'image' && value && typeof value === 'object' && !value.path) return null;
  node = expandDrawNode(node);
  if (node === true || value == null) return value;
  if (Array.isArray(node)) return Array.isArray(value) ? value.map(item => projectDrawn(item, node[0])) : value;
  if (typeof node !== 'object' || typeof value !== 'object' || Array.isArray(value)) return value;
  return Object.fromEntries(Object.entries(value).filter(([key]) => key in node).map(([key, item]) => [key, projectDrawn(item, (node as DrawFields)[key])]));
}

/** @clause DES-ALL-3, DES-HOM-2 */
export function projectSection(template: string, section: Record<string, any>): Record<string, any> {
  const values = section.type === 'slot_section' ? section.content?.values : section.content;
  const fields = sectionDraws(template, section.type, section.layout, values);
  // Unsupported sections are opaque, read-only legacy, never silently converted.
  if (!fields) return section;
  return { ...section, content: section.type === 'slot_section' ? { ...section.content, values: projectDrawn(values, fields) } : projectDrawn(values, fields) };
}

/** @clause DES-ALL-3, DES-GAL-5 */
export function projectMedia(value: unknown): any {
  return projectDrawn(value, description.write.pages.media);
}
