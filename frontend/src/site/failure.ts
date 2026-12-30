import { MappingError } from './read/page-photos.ts';

/** Plain owner guidance, separate from technical messages and saved identifiers.
 * @clause DES-ALL-2, DES-ALL-4
 */
export function ownerFailureMessage(error: unknown, sectionLabel?: string): string {
  const generic = "This page can't be shown in Picture First right now.";
  if (!(error instanceof MappingError) || !error.reasonCode) return generic;
  const subject = error.sectionPosition !== undefined
    ? `Section ${error.sectionPosition}${sectionLabel ? ` (${sectionLabel})` : ''}` : 'This page';
  switch (error.reasonCode) {
    case 'unsupported_section': return `${subject} can't be shown on a Picture First site. Remove it or use a different section.`;
    case 'missing_photo': return `${subject} has a missing or unusable photo. Choose or replace the photo.`;
    case 'too_many_pictures': return `${subject} has too many pictures. Remove extra pictures and try again.`;
    case 'missing_text': return `${subject} is missing text. Fill in the missing words, including any photo description.`;
    case 'unsafe_link': return `${subject} needs a usable link. Correct the link or choose a page on this site.`;
    case 'invalid_value': return `${subject} has a field that can't be used. Check and correct the field.`;
    case 'missing_title': return `${subject} needs a title. Add a page title.`;
    case 'no_pictures': return `${subject} has no usable pictures. Add or select pictures with usable images.`;
    default: return generic;
  }
}
