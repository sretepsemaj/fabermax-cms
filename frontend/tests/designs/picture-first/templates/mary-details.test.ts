import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fromCms } from '../../../../src/designs/picture-first/cms.ts';
import { renderHome } from '../../../../src/designs/picture-first/templates/home/index.ts';
import { renderMediaIndex, renderMediaCategory, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import type { PageOptions } from '../../../../src/designs/picture-first/templates/page-head.ts';
import { site, library, content, imageUrl } from './fixture.ts';
const renderers = [
  (o: PageOptions) => renderHome(site,library,content(),imageUrl,o),
  (o: PageOptions) => renderMediaIndex(site,library,{title:'Work',categories:[{name:'Studies',path:'/work',image:'study-0'}]},imageUrl,'/work',o),
  (o: PageOptions) => renderMediaCategory(site,library,{title:'Studies',category:'studies'},imageUrl,()=>'/contact','/work',o),
  (o: PageOptions) => renderMediaPiece(site,library,{image:'study-1',backLabel:'Work',backPath:'/work'},imageUrl,()=>'/work/studies/a',()=>'/contact','/work',o),
  (o: PageOptions) => renderContentStory(site,library,{title:'Story',sections:[]},imageUrl,()=>'/file','/work',o),
  (o: PageOptions) => renderContentContact(site,library,{title:'Contact',image:'study-0',details:[],emailLink:'mailto:a@example.test'},imageUrl,'/work',o),
];
test('DES-PAG-2: absent, blank and escaped exact descriptions in every renderer', async () => {
  for(const render of renderers) {
    for(const value of [undefined,'',' \t\n']) assert.doesNotMatch(await render({head:{description:value,ogDescription:value}}),/(?:name|property)="(?:description|og:description|twitter:description)"/);
    const html = await render({head:{description:'  A < & "  ',ogDescription:'  B > &  '}});
    assert.ok(html.includes('name="description" content="  A &lt; &amp; &quot;  "'));
    for(const name of ['og:description','twitter:description']) assert.ok(html.includes(`="${name}" content="  B &gt; &amp;  "`));
  }
});
test('DES-TPL-4: omitted story heading removes only the heading markup', async () => {
  const story = {title:'Story',sections:library.images.slice(0,3).map((i,n)=>({number:n+1,heading:'Heading '+n,body:'Body '+n,image:i.id}))};
  const headed = await renderContentStory(site,library,story,imageUrl,()=>'/file');
  const sections = story.sections.map((s,i)=>i === 1 ? {...s,heading:undefined} : s);
  assert.equal(await renderContentStory(site,library,{...story,sections},imageUrl,()=>'/file'),headed.replace('<h2>Heading 1</h2>',''));
});
test('DES-TPL-5: exact published collection media page, heading/title precedence and omission', () => {
  const fixture = JSON.parse(readFileSync(new URL('../../fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
  for (const mode of ['heading', 'title', 'missing', 'unpublished', 'template', 'collection']) {
    const f = structuredClone(fixture);
    const page = f.pages.find((p: any) => p.path === '/pastels/desert-landscapes');
    const item = f.media.find((m: any) => m.collection === 'pastels' && m.category === 'desert-landscapes');
    page.title = 'Title < &'; page.nav_label = 'Never nav'; page.content.page_header.heading = '  Heading < &  ';
    if (mode === 'title') page.content.page_header.heading = ' ';
    if (mode === 'missing') f.pages = f.pages.filter((p: any) => p !== page);
    if (mode === 'unpublished') page.published = false;
    if (mode === 'template') page.template = 'content';
    if (mode === 'collection') page.path = '/other/desert-landscapes';
    const image = fromCms(f.site,f.pages,f.media).library.images.find(i => i.id === String(item.id))!;
    if (mode === 'heading') assert.equal(image.categoryLabel, '  Heading < &  ');
    else if (mode === 'title') assert.equal(image.categoryLabel, 'Title < &');
    else assert.ok(!Object.hasOwn(image,'categoryLabel'));
  }
});
test('DES-TPL-5: escaped gallery labels, fallback and subsequent Home slides', async () => {
  const labeled = {...library,images:library.images.map((i,n)=>({...i,...(n < 2 ? {categoryLabel:'Label < & '+n} : {})}))};
  const html = await renderHome(site,labeled,{...content(),featuredPieces:library.images.slice(0,3).map(i=>i.id)},imageUrl);
  assert.ok(html.includes('<p class="g-eyebrow">Label &lt; &amp; 0</p>'));
  assert.ok(html.includes('&quot;category&quot;:&quot;Label &lt; &amp; 1&quot;'));
  assert.ok(html.includes('&quot;category&quot;:&quot;studies&quot;'));
  const gallery = await renderMediaCategory(site,labeled,{title:'Gallery',category:'studies'},imageUrl,()=>'/contact');
  assert.ok(gallery.includes('<p class="g-eyebrow">Label &lt; &amp; 1</p>'));
  assert.ok(gallery.includes('<p class="g-eyebrow">studies</p>'));
});
