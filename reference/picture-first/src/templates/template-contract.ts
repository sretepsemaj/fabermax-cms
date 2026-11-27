import { SCREENS } from '../screens/screens.ts';
import type { ScreenName } from '../screens/screens.ts';

export type SlotType = 'string' | 'number' | 'boolean' | 'array' | 'object';
export interface TemplateSlot { type: SlotType; required: boolean }
export type TemplateDeclaration = (
  | { name: 'Home'; view: null }
  | { name: 'Media'; view: 'index' | 'category' }
  | { name: 'Content'; view: 'story' | 'contact' }
) & {
  slots: Record<string, TemplateSlot>;
  layouts: Record<ScreenName, string>;
  driver: 'clock' | 'scroll';
  allowsGrid: boolean;
};

const own = (value: object, key: string): boolean => Object.prototype.hasOwnProperty.call(value, key);
const record = (value: unknown): value is Record<string, unknown> =>
  value !== null && typeof value === 'object' && !Array.isArray(value);
const nonblank = (value: unknown): value is string => typeof value === 'string' && value.trim().length > 0;
const slotTypes: readonly string[] = ['string', 'number', 'boolean', 'array', 'object'];

/** Declaration validation only; no rendering or generator integration.
 * @clause TPL-CON-1, TPL-CON-3
 */
export function defineTemplate(input: unknown): TemplateDeclaration {
  const name = record(input) && nonblank(input.name) ? input.name : '<unnamed>';
  const fail = (field: string, problem: string): never => { throw new Error(`${name}: ${field} ${problem}`); };
  if (!record(input)) return fail('declaration', 'must be a non-null, non-array object');
  for (const field of ['name', 'view', 'slots', 'layouts', 'driver', 'allowsGrid']) {
    if (!own(input, field)) fail(field, 'must be supplied as an own property');
  }
  if (!['Home', 'Media', 'Content'].includes(input.name as string)) fail('name', 'must be Home, Media, or Content');
  const validView = input.name === 'Home' ? input.view === null
    : input.name === 'Media' ? input.view === 'index' || input.view === 'category'
    : input.view === 'story' || input.view === 'contact';
  if (!validView) fail('view', `is invalid for ${name}`);
  if (!record(input.slots)) return fail('slots', 'must be a record');
  for (const [slot, descriptor] of Object.entries(input.slots)) {
    if (!nonblank(slot)) fail('slot name', 'must be nonblank');
    if (!record(descriptor)) return fail(`slot ${slot}`, 'must be a descriptor record');
    if (!own(descriptor, 'type') || !slotTypes.includes(descriptor.type as string)) fail(`slot ${slot}.type`, 'must be a supported slot type');
    if (!own(descriptor, 'required') || typeof descriptor.required !== 'boolean') fail(`slot ${slot}.required`, 'must be an explicit boolean');
  }
  if (!record(input.layouts)) return fail('layouts', 'must be a record');
  const screens = SCREENS.map(screen => screen.name);
  const keys = Object.keys(input.layouts);
  for (const screen of screens) {
    if (!keys.includes(screen)) fail(`layouts.${screen}`, 'must have an own enumerable entry');
    if (!nonblank(input.layouts[screen])) fail(`layouts.${screen}`, 'must be a nonblank string');
  }
  for (const key of keys) if (!screens.includes(key as ScreenName)) fail(`layouts.${key}`, 'is an unknown screen');
  if (input.driver !== 'clock' && input.driver !== 'scroll') fail('driver', 'must be clock or scroll');
  if (typeof input.allowsGrid !== 'boolean') fail('allowsGrid', 'must be an explicit boolean');
  if (input.allowsGrid && !(input.name === 'Media' && input.view === 'index')) fail('allowsGrid', `grid is forbidden for ${name}/${input.view}`);
  return input as TemplateDeclaration;
}

export interface ContentDiagnostic {
  template: string;
  slot: string;
  kind: 'missing' | 'type';
  message: string;
}

/** Shallow slot checks, in declaration order.
 * @clause TPL-CON-1
 */
export function checkContent(template: TemplateDeclaration, content: unknown): ContentDiagnostic[] {
  defineTemplate(template);
  if (!record(content)) throw new Error(`${template.name}: content must be a non-null, non-array object`);
  const diagnostics: ContentDiagnostic[] = [];
  for (const [slot, descriptor] of Object.entries(template.slots)) {
    const absent = !own(content, slot) || content[slot] === undefined;
    if (absent) {
      if (descriptor.required) diagnostics.push({ template: template.name, slot, kind: 'missing', message: `${template.name}: slot ${slot} is missing (required)` });
      continue;
    }
    const value = content[slot];
    const valid = descriptor.type === 'array' ? Array.isArray(value)
      : descriptor.type === 'object' ? record(value)
      : descriptor.type === 'number' ? typeof value === 'number' && Number.isFinite(value)
      : typeof value === descriptor.type;
    if (!valid) diagnostics.push({ template: template.name, slot, kind: 'type', message: `${template.name}: slot ${slot} must be ${descriptor.type}` });
  }
  return diagnostics;
}
