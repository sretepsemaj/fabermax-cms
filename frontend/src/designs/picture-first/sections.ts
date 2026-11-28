import type { CmsPage } from '../../features/pages/core/types.ts';
import type { MediaPublicItem } from '../../features/media/core/types.ts';
import type { Library } from './library.ts';
import type { ContentContactContent, ContentStoryContent, Link, TextSection } from './templates/content/index.ts';
import { safeAddress } from './templates/content/text.ts';
import { MappingError, nonblank, pagePhotos } from './page-photos.ts';

type RecordValue = Record<string, any>;
const object = (value: unknown, field: string): RecordValue => {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new MappingError(`${field}: invalid object`);
  return value as RecordValue;
};
const required = (value: unknown, field: string): string => {
  if (!nonblank(value)) throw new MappingError(`${field}: missing text`);
  return value;
};
export const sitePath = (path: unknown): path is string => typeof path === 'string' && (path === '/' || /^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(path)) && path.split('/').every(p => p !== '.' && p !== '..');
export function mappedLink(value: unknown, context: string): Link {
  const link = object(value, context), label = required(link.label, `${context} label`);
  const href = required(link.href, `${context} href`);
  if (sitePath(href)) return { label, path: href };
  if (safeAddress(href)) return { label, address: href };
  throw new MappingError(`${context}: unsafe link ${href}`);
}
export function sectionsOf(page: CmsPage): RecordValue[] {
  const content = object(page.content, page.path);
  if (content.schema !== 'page.sections.v1' || !Array.isArray(content.sections)) throw new MappingError(`${page.path}: unsupported section schema`);
  return content.sections.map((s: unknown, i: number) => object(s, `${page.path} section ${i + 1}`));
}
const layouts: Record<string, string[]> = {
  content_hero: ['centered', 'image_right'], rich_text: ['default'], image_link_text: ['image_left', 'image_right'],
  contact_intro: ['left', 'center', 'right'], contact_details: ['left', 'center', 'right'],
  slot_section: ['feature_split', 'text', 'link_list', 'contact_visit', 'picture_scenes', 'faq', 'call_to_action'],
};

/** Map saved values only, preserving section order or reporting incompatibility.
 * @clause DES-MAP-2, DES-MAP-4
 */
export function mapSections(page: CmsPage, library: Library, media: MediaPublicItem[]) {
  const photos = pagePhotos(library, media);
  const story: ContentStoryContent = { title: required(page.title, `${page.path} title`), sections: [], textSections: [] };
  let contact: ContentContactContent | undefined;
  const texts = story.textSections!;
  for (const [index, section] of sectionsOf(page).entries()) {
    const context = `${page.path} section ${index + 1} (${section.id ?? section.type})`;
    if (!layouts[section.type]?.some(layout => section.layout === `${section.type}.${layout}`)) throw new MappingError(`${context}: unsupported type/layout ${section.type} ${section.layout}`);
    const content = object(section.content, context);
    const v = section.type === 'slot_section' ? object(content.values, context) : content;
    const layout = section.layout.split('.').at(-1);
    const fields: Record<string, string[]> = {
      feature_split: ['title', 'heading', 'story', 'body', 'eyebrow', 'photo', 'action'],
      text: ['title', 'heading', 'body', 'eyebrow'],
      link_list: ['title', 'intro', 'links'],
      picture_scenes: ['title', 'intro', 'sections'],
      faq: ['title', 'intro', 'questions'],
      call_to_action: ['title', 'text', 'action', 'second_action'],
      contact_visit: ['title', 'intro', 'photo', 'email', 'phone', 'address', 'address_label', 'hours', 'hours_label', 'reach_label', 'action'],
      content_hero: ['headline', 'body', 'image', 'eyebrow', 'primary_action'],
      rich_text: ['heading', 'body'], image_link_text: ['heading', 'body', 'image'],
      contact_intro: ['eyebrow', 'heading', 'body'], contact_details: ['email', 'phone', 'location'],
    };
    const allowed = fields[section.type === 'slot_section' ? layout : section.type];
    for (const [key, value] of Object.entries(v)) if (!allowed.includes(key) && value !== null && value !== undefined && value !== '') throw new MappingError(`${context}: unsupported field ${key}`);
    if (layout === 'picture_scenes' || layout === 'faq') {
      for (const key of ['title', 'intro']) {
        if (v[key] != null && typeof v[key] !== 'string') throw new MappingError(`${context}: invalid ${key}`);
        if (nonblank(v[key]) && !(layout === 'picture_scenes' && key === 'title' && v[key] === page.title)) throw new MappingError(`${context}: unrepresentable ${key}`);
      }
      if (layout === 'faq') {
        if (!Array.isArray(v.questions)) throw new MappingError(`${context}: invalid questions`);
        texts.push({ kind: 'questions', questions: v.questions.map((value: unknown) => {
          const q = object(value, context);
          if (Object.keys(q).some(k => !['question', 'answer'].includes(k) && q[k] != null && q[k] !== '')) throw new MappingError(`${context}: unknown question value`);
          return { question: required(q.question, context), answer: required(q.answer, context) };
        }) });
      } else {
        if (!Array.isArray(v.sections) || contact || texts.length || story.sections.length + v.sections.length > 4) throw new MappingError(`${context}: unrepresentable pictures`);
        for (const [position, value] of v.sections.entries()) {
          const part = object(value, context);
          if (Object.keys(part).some(k => !['number', 'heading', 'body', 'image', 'link'].includes(k) && part[k] != null && part[k] !== '')) throw new MappingError(`${context}: unknown picture value`);
          if (part.heading != null && typeof part.heading !== 'string') throw new MappingError(`${context}: invalid heading`);
          const number = typeof part.number === 'string' && part.number.trim() !== '' && Number.isFinite(Number(part.number)) ? Number(part.number) : position + 1;
          story.sections.push({ number, ...(nonblank(part.heading) ? { heading: part.heading } : {}), body: required(part.body, context), image: photos.add(part.image, context), ...(part.link != null && part.link !== '' ? { link: mappedLink(part.link, context) } : {}) });
        }
      }
      continue;
    }
    if (layout === 'call_to_action') {
      if (v.text != null && typeof v.text !== 'string') throw new MappingError(`${context}: invalid text`);
      texts.push({ kind: 'links', title: required(v.title, context), ...(nonblank(v.text) ? { intro: v.text } : {}), links: [v.action, v.second_action].filter(value => value != null && value !== '').map(value => mappedLink(value, context)) });
      continue;
    }
    if (layout === 'contact_visit') {
      if (page.template !== 'contact' || contact || index !== 0) throw new MappingError(`${context}: contact section order cannot be represented`);
      const email = mappedLink(v.email, `${context} email`);
      if (!('address' in email) || !email.address?.startsWith('mailto:')) throw new MappingError(`${context}: email must be mailto`);
      contact = { title: required(v.title, `${context} title`), ...(nonblank(v.intro) ? { intro: v.intro } : {}), image: photos.add(v.photo, context), emailLink: email.address, details: [{ label: 'Email', text: email.label }], textSections: texts };
      if (v.phone) contact.details.push({ label: 'Phone', text: mappedLink(v.phone, `${context} phone`).label });
      for (const key of ['address', 'hours']) if (nonblank(v[key])) contact.details.push({ label: nonblank(v[`${key}_label`]) ? v[`${key}_label`] : key === 'address' ? 'Address' : 'Hours', text: v[key] });
      continue;
    }
    if (section.type === 'contact_details') {
      if (!contact || texts.length) throw new MappingError(`${context}: contact details need a preceding photo and cannot reorder text`);
      if (nonblank(v.email)) {
        const address = v.email.startsWith('mailto:') ? v.email : `mailto:${v.email}`;
        if (!safeAddress(address)) throw new MappingError(`${context}: invalid email`);
        contact.details.push({ label: 'Email', text: v.email });
        contact.emailLink = address;
      }
      if (nonblank(v.phone)) contact.details.push({ label: 'Phone', text: v.phone });
      if (nonblank(v.location)) contact.details.push({ label: 'Address', text: v.location });
      continue;
    }
    if (layout === 'link_list') {
      if (!Array.isArray(v.links)) throw new MappingError(`${context}: invalid links list`);
      const links = v.links.map((entry: unknown) => {
        const e = object(entry, context);
        if (nonblank(e.note)) throw new MappingError(`${context}: link note cannot be represented`);
        return mappedLink(e.link ?? e, context);
      });
      texts.push({ kind: 'links', title: required(v.title, `${context} title`), ...(nonblank(v.intro) ? { intro: v.intro } : {}), links });
      continue;
    }
    const heading = v.title ?? v.heading ?? v.headline;
    const body = required(v.story ?? v.body, `${context} body`);
    const photo = v.photo ?? v.image;
    if (photo) {
      if (contact || texts.length) throw new MappingError(`${context}: picture after text cannot be represented in order`);
      if (story.sections.length === 4) throw new MappingError(`${context}: more than four picture sections`);
      story.sections.push({ heading: required(heading, `${context} heading`), body, image: photos.add(photo, context), ...(nonblank(v.eyebrow) ? { eyebrow: v.eyebrow } : { number: index + 1 }), ...(v.action || v.primary_action ? { link: mappedLink(v.action ?? v.primary_action, context) } : {}) });
    } else {
      if (layout === 'feature_split' || section.type === 'image_link_text') throw new MappingError(`${context}: missing required photo`);
      if (nonblank(v.eyebrow) || v.action || v.primary_action) throw new MappingError(`${context}: text eyebrow/action cannot be represented`);
      const text: TextSection = { kind: 'text', ...(nonblank(heading) ? { heading } : {}), body };
      texts.push(text);
    }
  }
  if (page.template === 'contact' && !contact) throw new MappingError(`${page.path}: missing contact photo/email`);
  return { library: photos.library, story, contact };
}
