import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const spec = readFileSync(new URL('../../../src/designs/designs.md', import.meta.url), 'utf8');
const table = spec.split('\n### DES-SET-3\n')[1].split('\n### ')[0];
export function documented(screen) {
  const fields = new Set();
  for (const row of table.split('\n')) {
    const [, area, column] = row.split('|').map(s => s.trim());
    if (!area?.startsWith(screen)) continue;
    let prefix = area === 'Page content' ? 'content.' : '';
    for (const [,key] of column.matchAll(/`([^`]+)`/g)) {
      if (area.startsWith('Site,') && key.includes('.')) prefix = key.slice(0,key.lastIndexOf('.')+1);
      fields.add(key.includes('.') ? key : prefix + key);
    }
  }
  return fields;
}

// Names that differ between a compiled HTML control and the stored setting.
// Do not discard unknown prefixes, unchecked controls, or whole nested objects.
const palette = ['background','surface','text','soft_text','brand','accent','dark'];
const aliases = {
  'Site,': { ...Object.fromEntries(palette.map(k=>['palette_'+k,'theme.colors.palette'])), palette_seed_mode:'theme.colors.palette',
    ...Object.fromEntries(['primary','brand','nav','heading'].map(k=>[k+'_font','theme.fonts.'+k])),
    ...Object.fromEntries(['site_name','tagline','logo_media_key','logo_alt_text','look'].map(k=>[k,'identity.'+k])),
    default_seo_title:'seo_defaults.title',default_seo_description:'seo_defaults.description' },
  Footer: {custom_links_json:'content.custom_links',social_links_json:'content.social_links',tagline:'content.tagline',copyright_mode:'content.copyright',copyright_text:'content.copyright'},
  'Picture details': {category_choice:'category',isPublished:'status',is_published:'status',isFeatured:'is_featured'},
  Page: {'gallery-opens-as':'content.opens_as','image-page-header-heading':'content.page_header','image-page-header-intro':'content.page_header',sectionTemplateSelect:'content.sections',image_show_page_header:'content.show_page_header',show_page_header:'content.show_page_header'},
};
const hiddenMetadata = {
  'Site,':['palette_source','palette_ready_key',...['primary','brand','nav','heading'].map(k=>'saved_'+k+'_font')],
  Page:['id','__unused_section_image_picker'], 'Picture details':['file_key'],
};
export function auditControls(screen, controls) {
  const rows = documented(screen);
  for (const {name,type,id,hidden,hooks=[]} of controls) {
    // A few controls are read by script rather than by their HTML name. Match
    // their precise hook and input type, not every unnamed or hidden field.
    if (!name) {
      if (screen === 'Site,' && type === 'hidden' && (hooks.includes('data-logo-path-input') || hooks.includes('data-logo-thumb-path-input'))) continue;
      const indirect = [
        ['Site,','file','data-logo-file-input','identity.logo_media_key'], ['Site,','color','data-palette-seed','theme.colors.palette'],
        ['Page','file','data-image-file-input','content.sections'], ['Page','select-one','data-opens-as','content.opens_as'],
        ['Page','text','data-header-link-label','content.page_header'], ['Page','text','data-header-link-address','content.page_header'],
      ].find(([area,kind,hook]) => screen === area && type === kind && hooks.includes(hook));
      assert.ok(indirect && rows.has(indirect[3]), `${screen}: undocumented control ${id || hooks.join(' ')}`);
      continue;
    }
    if (type === 'hidden' && hiddenMetadata[screen]?.includes(name)) continue;
    // This exact textarea carries the structured editor, audited at the PATCH boundary.
    if (screen === 'Page' && name === 'content_json' && type === 'textarea' && id === 'contentJson' && hidden) continue;
    assert.ok(rows.has(aliases[screen]?.[name] ?? name), `${screen}: undocumented control ${name}`);
  }
}
