import { test } from 'node:test';
import assert from 'node:assert/strict';
import { start, astro } from '../../../support/picture-first-copies.mjs';
import { publicPageHead, pictureGalleryTitle } from '../../../../src/designs/picture-first/public-head.ts';

const strip = html => html.replace(/<title>[^<]*<\/title>/g, '').replace(/<meta\b(?=[^>]*(?:name="(?:description|twitter:title|twitter:description)"|property="(?:og:title|og:description)"))[^>]*>/g, '');
const escape = text => text.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const stamp = '2026-01-01T00:00:00Z';
const page = (id, path, title, template, extra = {}) => ({ id, path, title, template, published:true, show_in_nav:false, nav_parent_id:null, nav_order:null, content:{schema:'page.sections.v1',sections:[]}, created_at:stamp, updated_at:stamp, ...extra });

test('picture SEO uses routed facts in identical visitor/export heads; old documents differ only in allowed tags', { timeout: 60000 }, async () => {
  const h = await start(false);
  try {
    const { renderSitePage } = await h.load('src/designs/picture-first/site.ts');
    h.site.identity.site_name = 'Synthetic Studio';
    h.state.pages = [page(1,'/work','Collection title','media'), page(2,'/work/views','Gallery title','media', {nav_parent_id:1, content:{page_header:{heading:'Not the SEO gallery',intro:''}}})];
    const base = { ...h.state.media[0], id:101, title:'Blue & Violet', description:'', collection:'work', category:'views', slug:'view', materials:['', 'Pastel on paper','Wood'], size:'12 x 16 inches' };
    const path='/work/views/view';
    const cases = [
      [{}, 'Blue & Violet, pastel on paper by Synthetic Studio', 'Pastel on paper, 12 x 16 inches, from the Gallery title by Synthetic Studio.'],
      [{materials:[],size:null}, 'Blue & Violet by Synthetic Studio', 'From the Gallery title by Synthetic Studio.'],
      [{description:'Own words & <detail>.'}, 'Blue & Violet, pastel on paper by Synthetic Studio', 'Own words & <detail>.'],
      [{materials:[],size:'   '}, 'Blue & Violet by Synthetic Studio', 'From the Collection title by Synthetic Studio.', 'collection'],
      [{materials:[],size:null}, 'Blue & Violet by Synthetic Studio', 'By Synthetic Studio.', 'none'],
      [{materials:[],size:'12 inches'}, 'Blue & Violet by Synthetic Studio', '12 inches by Synthetic Studio.', 'none'],
    ];
    const originalPages=structuredClone(h.state.pages);
    for (const [changes,title,description,gallery] of cases) {
      h.state.pages = gallery === 'none' ? [] : gallery === 'collection' ? originalPages.slice(0,1) : originalPages;
      const picture={...base,...changes}; h.state.media=[picture];
      const a=astro(h.state.host,path), canonical=a.url.href;
      const live=await h.respond(a,h.site,path); assert.equal(live.status,200); const html=await live.text();
      process.env.CMS_EXPORT_SNAPSHOT_DIR='/unused-synthetic-snapshot';
      const exported=await h.respond(a,h.site,path); delete process.env.CMS_EXPORT_SNAPSHOT_DIR;
      assert.equal(await exported.text(),html);
      assert.ok(html.includes(`<title>${escape(title)}</title>`));
      for (const [attribute,key,value] of [['name','description',description],['property','og:title',title],['property','og:description',description],['name','twitter:title',title],['name','twitter:description',description]]) assert.ok(html.includes(`<meta ${attribute}="${key}" content="${escape(value)}">`));
      // Frozen pre-change head formula, not replacement full-document goldens.
      const oldDescription=picture.description||picture.title;
      const oldHead={lang:'en', description:oldDescription,canonical,ogTitle:`${picture.title} — ${h.site.identity.site_name}`,ogDescription:oldDescription,ogUrl:canonical};
      const reference=await renderSitePage({site:h.site,pages:h.state.pages,media:[picture],path,page:oldHead,href:p=>p,imageUrl:p=>p,footer:{show_site_name:true}});
      assert.equal(reference.kind,'page'); assert.equal(strip(html),strip(reference.html));
    }
    const long='Quiet violet mountains beyond the road beneath the evening sky '.repeat(5).trim();
    const picture={...base,title:long,description:long};
    const head=publicPageHead({site:h.site,picture,canonical:''});
    for(const [value,limit] of [[head.title,60],[head.description,160]]) {assert.ok(value.length<=limit);assert.ok(long.startsWith(value));assert.equal(long[value.length],' ');}
    const ordinary=page(3,'/about','About','content',{seo_title:'Owner title',seo_description:'Owner description'});
    h.state.pages=[ordinary];
    const canonical=astro(h.state.host,'/about').url.href;
    const old={lang:'en',description:'Owner description',canonical,ogTitle:'Owner title',ogDescription:'Owner description',ogUrl:canonical};
    assert.deepEqual(publicPageHead({site:h.site,page:ordinary,canonical}),old);
    const reference=await renderSitePage({site:h.site,pages:[ordinary],media:h.state.media,path:'/about',page:old,href:p=>p,imageUrl:p=>p,footer:{show_site_name:true}});
    assert.equal(reference.kind,'page'); assert.equal(await (await h.respond()).text(),reference.html);
    assert.equal(pictureGalleryTitle([page(4,'/work/views','Draft','media',{published:false})],base),undefined);
  } finally { await h.close(); }
});
