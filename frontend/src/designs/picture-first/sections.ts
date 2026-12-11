import type { CmsPage } from '../../features/pages/core/types.ts';
import type { MediaPublicItem } from '../../features/media/core/types.ts';
import type { Library } from './library.ts';
import type { ContactSection, ContentStoryContent, Link, TextSection } from './templates/content/index.ts';
import { contactAddress, safeAddress } from './templates/content/text.ts';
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
 * @clause DES-CON-1, DES-CON-2, DES-MAP-2, DES-MAP-4
 */
export function mapSections(page: CmsPage, library: Library, media: MediaPublicItem[]) {
  const photos = pagePhotos(library, media);
  const story: ContentStoryContent = { title: required(page.title, `${page.path} title`), sections: [], textSections: [] };
  const texts = story.textSections!;
  const order: NonNullable<ContentStoryContent['order']> = [];
  const hasText = () => texts.some(s => s.kind !== 'contact');
  const addText = (s: TextSection) => { order.push({ kind: 'text', index: texts.length }); texts.push(s); };
  const populated = (v: unknown) => v !== undefined && v !== null && v !== '';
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
      contact_visit: ['title', 'name', 'socials', 'intro', 'photo', 'email', 'phone', 'address', 'address_label', 'hours', 'hours_label', 'reach_label', 'action'],
      content_hero: ['headline', 'body', 'image', 'eyebrow', 'primary_action'],
      rich_text: ['heading', 'body'], image_link_text: ['heading', 'body', 'image'],
      contact_intro: ['eyebrow', 'heading', 'body'], contact_details: ['email', 'phone', 'location'],
    };
    const allowed = fields[section.type === 'slot_section' ? layout : section.type];
    for (const [key, value] of Object.entries(v)) if (!allowed.includes(key) && (layout === 'contact_visit' || (value !== null && value !== undefined && value !== ''))) throw new MappingError(`${context}: unsupported field ${key}`);
    if (layout === 'picture_scenes' || layout === 'faq') {
      for (const key of ['title', 'intro']) {
        if (v[key] != null && typeof v[key] !== 'string') throw new MappingError(`${context}: invalid ${key}`);
        if (nonblank(v[key]) && !(layout === 'picture_scenes' && key === 'title' && v[key] === page.title)) throw new MappingError(`${context}: unrepresentable ${key}`);
      }
      if (layout === 'faq') {
        if (!Array.isArray(v.questions)) throw new MappingError(`${context}: invalid questions`);
        addText({ kind: 'questions', questions: v.questions.map((value: unknown) => {
          const q = object(value, context);
          if (Object.keys(q).some(k => !['question', 'answer'].includes(k) && q[k] != null && q[k] !== '')) throw new MappingError(`${context}: unknown question value`);
          return { question: required(q.question, context), answer: required(q.answer, context) };
        }) });
      } else {
        if (!Array.isArray(v.sections) || hasText() || story.sections.length + v.sections.length > 4) throw new MappingError(`${context}: unrepresentable pictures`);
        for (const [position, value] of v.sections.entries()) {
          const part = object(value, context);
          if (Object.keys(part).some(k => !['number', 'heading', 'body', 'image', 'link'].includes(k) && part[k] != null && part[k] !== '')) throw new MappingError(`${context}: unknown picture value`);
          if (part.heading != null && typeof part.heading !== 'string') throw new MappingError(`${context}: invalid heading`);
          const number = typeof part.number === 'string' && part.number.trim() !== '' && Number.isFinite(Number(part.number)) ? Number(part.number) : position + 1;
          order.push({ kind: 'picture', index: story.sections.length });
          story.sections.push({ number, ...(nonblank(part.heading) ? { heading: part.heading } : {}), body: required(part.body, context), image: photos.add(part.image, context), ...(part.link != null && part.link !== '' ? { link: mappedLink(part.link, context) } : {}) });
        }
      }
      continue;
    }
    if (layout === 'call_to_action') {
      if (v.text != null && typeof v.text !== 'string') throw new MappingError(`${context}: invalid text`);
      addText({ kind: 'links', title: required(v.title, context), ...(nonblank(v.text) ? { intro: v.text } : {}), links: [v.action, v.second_action].filter(value => value != null && value !== '').map(value => mappedLink(value, context)) });
      continue;
    }
    if (layout === 'contact_visit') {
      const contact: ContactSection = { kind: 'contact' };
      const contactLink = (value: unknown, field: string) => {
        const l = object(value, field);
        if (Object.keys(l).some(k => !['label', 'href', 'target_type', 'page_id'].includes(k)) ||
            (l.target_type != null && !['cms_page', 'external_url'].includes(l.target_type)) ||
            (l.page_id != null && !Number.isInteger(l.page_id))) throw new MappingError(`${field}: invalid link fields`);
        return mappedLink(l, field);
      };
      for (const key of ['title', 'name', 'intro', 'address', 'hours', 'reach_label', 'address_label', 'hours_label'] as const) {
        if (populated(v[key]) && typeof v[key] !== 'string') throw new MappingError(`${context}: invalid ${key}`);
        if (nonblank(v[key])) contact[key] = v[key];
      }
      for (const key of ['email', 'phone', 'action'] as const) if (populated(v[key])) {
        const link = contactLink(v[key], `${context} ${key}`);
        if (key !== 'action' && (!link.address || !contactAddress(key, link.address))) throw new MappingError(`${context}: invalid ${key} destination`);
        contact[key] = link;
      }
      if (populated(v.photo)) {
        const photo = object(v.photo, `${context} photo`);
        if (Object.keys(photo).some(k => !['source', 'path', 'thumb_path', 'alt', 'shape', 'link'].includes(k)) ||
            (photo.source != null && photo.source !== 'path') ||
            (photo.shape != null && !['natural', 'square', 'wide'].includes(photo.shape)) ||
            ['path', 'thumb_path', 'alt'].some(k => photo[k] != null && typeof photo[k] !== 'string')) throw new MappingError(`${context}: invalid photo`);
        // A section's explicit alt belongs to this photo, not the shared media record.
        contact.image = photos.add(photo, context, true);
      }
      if (populated(v.socials)) {
        if (!Array.isArray(v.socials)) throw new MappingError(`${context}: invalid socials`);
        contact.socials = v.socials.flatMap((value: unknown) => {
          const item = object(value, `${context} social`);
          if (Object.keys(item).some(k => k !== 'link')) throw new MappingError(`${context}: unknown social field`);
          return populated(item.link) ? [contactLink(item.link, `${context} social link`)] : [];
        });
      }
      addText(contact);
      continue;
    }
    if (section.type === 'contact_details') {
      const contact: ContactSection = { kind: 'contact' };
      for (const key of ['email', 'phone', 'location']) if (v[key] != null && typeof v[key] !== 'string') throw new MappingError(`${context}: invalid ${key}`);
      for (const key of ['email', 'phone'] as const) if (nonblank(v[key])) {
        const prefix = key === 'email' ? 'mailto:' : 'tel:';
        const href = v[key].toLowerCase().startsWith(prefix) ? v[key] : prefix + (key === 'phone' ? v[key].replace(/[\s().-]/g, '') : v[key]);
        if (!contactAddress(key, href)) throw new MappingError(`${context}: invalid ${key}`);
        contact[key] = mappedLink({ label: v[key], href }, context);
      }
      if (nonblank(v.location)) contact.address = v.location;
      addText(contact);
      continue;
    }
    if (layout === 'link_list') {
      if (!Array.isArray(v.links)) throw new MappingError(`${context}: invalid links list`);
      const links = v.links.map((entry: unknown) => {
        const e = object(entry, context);
        if (nonblank(e.note)) throw new MappingError(`${context}: link note cannot be represented`);
        return mappedLink(e.link ?? e, context);
      });
      addText({ kind: 'links', title: required(v.title, `${context} title`), ...(nonblank(v.intro) ? { intro: v.intro } : {}), links });
      continue;
    }
    const heading = v.title ?? v.heading ?? v.headline;
    const body = required(v.story ?? v.body, `${context} body`);
    const photo = v.photo ?? v.image;
    if (photo) {
      if (hasText()) throw new MappingError(`${context}: picture after text cannot be represented in order`);
      if (story.sections.length === 4) throw new MappingError(`${context}: more than four picture sections`);
      order.push({ kind: 'picture', index: story.sections.length });
      story.sections.push({ heading: required(heading, `${context} heading`), body, image: photos.add(photo, context), ...(nonblank(v.eyebrow) ? { eyebrow: v.eyebrow } : { number: index + 1 }), ...(v.action || v.primary_action ? { link: mappedLink(v.action ?? v.primary_action, context) } : {}) });
    } else {
      if (layout === 'feature_split' || section.type === 'image_link_text') throw new MappingError(`${context}: missing required photo`);
      if (nonblank(v.eyebrow) || v.action || v.primary_action) throw new MappingError(`${context}: text eyebrow/action cannot be represented`);
      const text: TextSection = { kind: 'text', ...(nonblank(heading) ? { heading } : {}), body };
      addText(text);
    }
  }
  if (texts.some(s => s.kind === 'contact' && Object.entries(s).some(([key, value]) => key !== 'kind' && (Array.isArray(value) ? value.length > 0 : !!value))) && story.sections.length) story.order = order;
  return { library: photos.library, story };
}
