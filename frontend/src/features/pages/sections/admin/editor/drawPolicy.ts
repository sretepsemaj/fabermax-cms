import { pictureFirstDraws } from '../../../../../designs/picture-first/draws';
import { readSections } from './read';

type Section = Record<string, any>;
const siteLink = (v: any) => v && typeof v.label === 'string' && v.label.trim() && typeof v.href === 'string' && (v.href === '/' || /^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(v.href)) && !v.href.split('/').some((p: string) => p === '.' || p === '..');
const values = (s: Section) => s.content?.values ?? {};
const identity = (s: Section) => JSON.stringify([s.id, s.type, s.layout]);
const home = (editor: HTMLElement) => editor.dataset.pictureFirst === 'true' && editor.dataset.sectionTemplate === 'home';

/** Guard effective Home choices, allowing saved occurrences to move or be removed. */
export function homeChangesAllowed(editor: HTMLElement, before: Section[], after: Section[]): boolean {
 if (!home(editor)) return true;
 if (after.filter(s => s.layout === 'slot_section.doorways').length > 1 || after.some(s => s.layout === 'slot_section.doorways' && values(s).doors?.length > 4)) return false;
 const reservations = before.map(s => ({ key: identity(s), photos: values(s).photos, action: values(s).action }));
 let strip = false, link = false;
 for (const section of after) {
  const v = values(section), key = identity(section);
  const previousIndex = reservations.findIndex(s => s.key === key);
  const previous = previousIndex < 0 ? undefined : reservations.splice(previousIndex, 1)[0];
  if (section.layout === 'slot_section.gallery_strip' && Array.isArray(v.photos) && v.photos.length) {
   if (v.photos.length > Math.max(pictureFirstDraws.write.conditions.home.maxPhotos, previous?.photos?.length ?? 0)) return false;
   if (strip && JSON.stringify(previous?.photos) !== JSON.stringify(v.photos)) return false;
   strip = true;
  }
  for (const [field, value] of Object.entries(v)) if (siteLink(value)) {
   if (link && section.layout === 'slot_section.call_to_action' && field === 'action' && !previous?.action) return false;
   link = true;
  }
 }
 return true;
}

/** Do not offer a second Home source or a newly shadowed Home link. */
export function refreshHomeChoices(editor: HTMLElement): void {
 if (!home(editor)) return;
 const sections = readSections(editor), limit = pictureFirstDraws.write.conditions.home.maxPhotos;
 const taken = (layout: string, except?: string) => sections.some(s => s.id !== except && (s.layout === layout || (layout === 'slot_section.call_to_action' && Object.values(values(s)).some(siteLink))));
 editor.querySelectorAll<HTMLOptionElement>('[data-template-select] option').forEach(option => { option.disabled = taken(option.value.replace(/^slot:/, '')); });
 editor.querySelectorAll<HTMLElement>('[data-section-editor-card]').forEach(card => {
  card.querySelectorAll<HTMLOptionElement>('[data-section-layout-select] option').forEach(option => { option.disabled = option.value !== card.dataset.sectionLayout && taken(option.value, card.dataset.sectionId); });
  const doors = card.querySelector('[data-slot-value="doors"]');
  doors?.querySelector<HTMLButtonElement>(':scope > [data-slot-list-action="add"]')?.toggleAttribute('disabled', (doors.querySelector(':scope > [data-slot-items]')?.children.length ?? 0) >= 4);
  const list = card.querySelector('[data-slot-value="photos"]');
  list?.querySelector<HTMLButtonElement>(':scope > [data-slot-list-action="add"]')?.toggleAttribute('disabled', (list.querySelector(':scope > [data-slot-items]')?.children.length ?? 0) >= limit);
 });
 const select = editor.querySelector<HTMLSelectElement>('[data-template-select]');
 editor.querySelector<HTMLButtonElement>('[data-add-page-section]')?.toggleAttribute('disabled', Boolean(select?.selectedOptions[0]?.disabled));
}
