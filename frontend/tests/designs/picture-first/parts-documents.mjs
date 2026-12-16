import { createHash } from 'node:crypto';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import assert from 'node:assert/strict';

const mary = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url)));
function joyce(mode, own, logo) {
  const page = (id, path, template, title, parent = null) => ({ id, path, template, title, published: true, show_in_nav: true, nav_parent_id: parent, nav_order: 10-id, nav_label: parent ? title + ' & more' : null, content: { schema:'page.sections.v1', sections: [] } });
  const pages = [page(1,'/','home','Home'), page(2,'/work','media','Work'), page(3,'/work/small','media','Small',2), page(4,'/about','content','Studio'), page(5,'/about/contact','contact','Contact',4)];
  const media = [1,2,3].map(id => ({ id, materials:[], media_type:'image', media_role:'media_image', status:'published', file_path:`/media/${id}.jpg`, width:80, height:100, alt_text:'Study '+id, title:'Study '+id, collection:'work', category:'small', slug:'piece-'+id, is_featured:true }));
  const photo = {source:'path',path:media[0].file_path,alt:'First study'};
  if (mode === 'own') pages[0].content.sections.push({type:'slot_section',layout:'slot_section.gallery_strip',content:{values:{photos:[{photo}]}}});
  if (mode === 'doors') {
    pages[0].content.sections.push({type:'slot_section',layout:'slot_section.doorways',content:{values:{doors:[{photo,title:'Studio',action:{label:'Enter',href:'/work',target_type:'cms_page',page_id:2}}]}}});
    pages[2].content.opens_as='grid';
  }
  return {site:{id:1, identity:{site_name:'Joyce & Gallery',tagline:'Small studies',page_design:'picture_first', ...(own && {look:'own'}), ...(logo && {logo_path:'/media/brand.svg'})}, seo_defaults:{}, theme:{fonts:{primary:'ubuntu',nav:'jost'},colors:{palette:{accent:'#21848a'}}}}, header:{layout_preset:logo?'stacked-centered':'logo-site-inline-split'}, footer:{show_site_name:!logo},pages, media};
}

/** Each digest covers unmodified UTF-8 document bytes produced by Vite SSR. */
export async function partDocuments({root=fileURLToPath(new URL('../../../',import.meta.url)), recordDocument} = {}) {
  const cacheDir = mkdtempSync(join(tmpdir(),'parts-vite-'));
  const server = await createServer({root,base:'/folio/',envFile:false,configFile:false,cacheDir,server:{middlewareMode:true,watch:null,hmr:false,ws:false}});
  try {
    const load = path => server.ssrLoadModule('/src/'+path+'.ts');
    const {renderSitePage} = await load('designs/picture-first/site');
    const {drawPictureFirstExport,requiredPictureFirstPaths} = await load('features/export/pictureFirst');
    const {renderNotFound} = await load('designs/picture-first/templates/not-found');
    const {renderContentContact} = await load('designs/picture-first/templates/content/contact');
    const {fromCms} = await load('designs/picture-first/cms');
    const {applyOwnLook} = await load('designs/picture-first/look');
    const href = path => '/folio'+path;
    const cases = [['Mary',structuredClone(mary)]];
    for (const mode of ['featured','own','doors']) for (const own of [false,true]) for (const logo of [false,true]) cases.push([`${mode}/${own}/${logo}`,joyce(mode,own,logo)]);
    const documents = {};
    for (const [label,data] of cases) {
      const saved = structuredClone(data), paths = requiredPictureFirstPaths(data);
      const out = documents[label] = {paths};
      const record = (key,html) => { assert.ok(html.startsWith('<!doctype html>')); recordDocument?.(label,key,html,data); out[key] = createHash('sha256').update(html).digest('hex'); };
      for (const path of [...paths,'/absent']) {
        const input = {...data,href,imageUrl:href,path};
        if (path === '/absent') record('site '+path, renderNotFound(input));
        else { const page = await renderSitePage(input); assert.equal(page.kind,'page',page.reason); record('site '+path,page.html); }
        const exported = await drawPictureFirstExport(data,path,'https://static.example'+href(path));
        assert.equal(exported.status,path === '/absent'?404:200); record('export '+path,exported.html);
      }
      if (label !== 'Mary') {
        const {site,library} = fromCms(data.site,data.pages,data.media,data.header);
        const html = await renderContentContact(site,library,{title:'Contact',image:'1',details:[{label:'Studio',text:'Gallery'}],emailLink:'mailto:gallery@example.test',navigation:[{label:'Contact',path:'/about/contact',current:true}]},i=>href(i.original),'/about/contact',{href});
        record('legacy',applyOwnLook(html,data.site,data.header,href));
      }
      assert.deepEqual(data,saved);
    }
    return documents;
  } finally { await server.close(); rmSync(cacheDir,{recursive:true,force:true}); }
}
