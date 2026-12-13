import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { mapSections } from '../../../src/designs/picture-first/sections.ts';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
const f = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
const about = f.pages.find((p: any) => p.path === '/about');
const contact = f.pages.find((p: any) => p.path === '/contact');
const parts = about.content.sections.find((s: any) => s.layout === 'slot_section.picture_scenes').content.values.sections;
const library = fromCms(f.site, f.pages, f.media).library;
const slot = (layout: string, values: any) => ({ type: 'slot_section', layout: 'slot_section.' + layout, content: { values } });
const esc = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
async function variant(sections: any[], expected = 'page', path = '/about') {
  const data = structuredClone(f); data.pages.find((p: any) => p.path === path).content.sections = sections;
  const result = await renderSitePage({ ...data, path }); assert.equal(result.kind, expected, JSON.stringify(sections)); return result;
}
test('DES-MAP-4: all live paths, exact About and Contact text, pictures, order and immutable input', async () => {
  const saved = structuredClone(f);
  const paths = [...f.pages.filter((p: any) => p.published).map((p: any) => p.path), ...f.media.filter((m: any) => m.media_type === 'image' && m.media_role === 'media_image' && m.collection && m.category && m.slug).map((m: any) => `/${m.collection}/${m.category}/${m.slug}`)];
  for (const path of paths) assert.equal((await renderSitePage({ ...f, path })).kind, 'page', path);
  const mapped = mapSections(about, library, f.media);
  assert.deepEqual(mapped.story.sections.map(s => mapped.library.images.find(i => i.id === s.image)!.original), parts.map((s: any) => s.image.path));
  assert.deepEqual(mapped.story.sections.map(s => [s.number, s.heading, s.body]), parts.map((s: any, i: number) => [i + 1, s.heading, s.body]));
  assert.deepEqual(mapped.story.textSections!.map(s => s.kind), ['text', 'text', 'text', 'questions', 'links']);
  for (const page of [about, contact]) {
    const result = await renderSitePage({ ...f, path: page.path }); assert.equal(result.kind, 'page'); if (result.kind !== 'page') return;
    const texts: string[] = [];
    function visit(value: any) { if (!value || typeof value !== 'object') return; for (const [key, item] of Object.entries(value)) { if (['title','intro','heading','body','question','answer','text','label'].includes(key) && typeof item === 'string' && item.trim()) texts.push(...item.split('\n\n')); else if (!['image','photo'].includes(key)) visit(item); } }
    for (const section of page.content.sections) visit(section.content.values);
    // DES-CNT-2 puts years in spans without losing any original escaped prose.
    const prose = result.html.replace(/<span class="c-year(?:-rest)?">|<\/span>/g, '');
    for (const text of texts) assert.ok(prose.includes(esc(text)), text);
    if (page === contact) { let last = -1; for (const label of [contact.content.sections[0].content.values.email.label, contact.content.sections[0].content.values.phone.label, 'See the work', 'View pastels', 'About Mary']) { const index = result.html.indexOf(label, last + 1); assert.ok(index > last); last = index; } assert.ok(result.html.includes('contact.webp')); }
  }
  assert.deepEqual(f, saved);
});
test('DES-MAP-4: scene rejection, aggregate limits, numbering, optional headings and headingless text', async () => {
  for (const values of [{title:'Other',sections:parts},{intro:'Intro',sections:parts},{sections:[...parts,parts[0]]},{sections:null},{sections:[{...parts[0],body:42}]},{sections:[{...parts[0],image:{path:'/missing'}}]},{sections:[{...parts[0],image:null}]},{sections:parts,unknown:'lost'}]) await variant([slot('picture_scenes', values)], 'classic');
  for (const link of [{label:'Safe',href:'/pastels'}, {label:'Safe',href:'https://example.test/'}, {label:'Unsafe',href:'javascript:bad'}, {label:'Unsafe',href:'//evil.test'}]) await variant([slot('picture_scenes',{sections:[{...parts[0],link}]})],link.label === 'Safe' ? 'page' : 'classic');
  for (const width of [null,0,-1,1.5]) {
    const data = structuredClone(f);
    data.media.find((m: any) => m.file_path === parts[0].image.path).width = width;
    assert.equal((await renderSitePage({...data,path:'/about'})).kind,'classic');
  }
  await variant([slot('picture_scenes',{sections:parts}),slot('picture_scenes',{sections:[parts[0]]})], 'classic');
  const ordered = await variant([slot('text',{body:'First'}),slot('picture_scenes',{sections:parts})]);
  if (ordered.kind === 'page') assert.ok(ordered.html.indexOf('First') < ordered.html.indexOf('<figure'));
  for (const title of [undefined,'','  ',about.title]) await variant([slot('picture_scenes',{title,sections:parts})]);
  for (const number of ['01','09','bad',undefined]) {
    const sections = [slot('picture_scenes',{sections:[{...parts[0],heading:undefined,number}]})];
    const mapped = mapSections({...about,content:{schema:'page.sections.v1',sections}},library,f.media);
    assert.equal(mapped.story.sections[0].number,number === '09' ? 9 : 1); assert.equal(mapped.story.sections[0].heading,undefined);
    await variant(sections);
  }
  const r = await variant([slot('text',{body:'No heading\n\nSecond'})]); if(r.kind === 'page') assert.ok(r.html.includes('<p>No heading</p>\n\n<p>Second</p>'));
});
test('DES-MAP-4: FAQ and CTA validation, safe links, zero/one/two actions and contact ordering', async () => {
  await variant([slot('faq',{questions:[]})]);
  const faq = await variant([slot('faq',{questions:[{question:'Why < &?',answer:'  First\n\nSecond  '}]})]);
  if(faq.kind === 'page') assert.ok(faq.html.includes('<p>  First</p>\n\n<p>Second  </p>'));
  for(const values of [{title:'FAQ',questions:[]},{intro:'Intro',questions:[]},{questions:null},{questions:[{question:'Q',answer:3}]},{questions:[{question:'',answer:'A'}]}]) await variant([slot('faq',values)],'classic');
  const a = {label:'First < &',href:'/pastels'}, b = {label:'Second',href:'https://example.test/?a=1&b=2'};
  for(const actions of [{},{action:a},{second_action:b},{action:a,second_action:b}]) {
    const r = await variant([slot('call_to_action',{title:'Invitation',text:'  Intro  ',...actions})]);
    if(r.kind === 'page') for(const action of Object.values(actions)) assert.ok(r.html.includes(`href="${esc(action.href)}">${esc(action.label)}</a>`));
  }
  for(const values of [{title:''},{title:'CTA',text:42},{title:'CTA',action:{label:'Bad',href:'javascript:alert(1)'}},{title:'CTA',second_action:{href:'/about'}},{title:'CTA',extra:'lost'}]) await variant([slot('call_to_action',values)],'classic');
  await variant([slot('call_to_action',{title:'Before'}),contact.content.sections[0]],'page','/contact');
  await variant([contact.content.sections[0],slot('call_to_action',{title:'After',action:a})],'page','/contact');
});
