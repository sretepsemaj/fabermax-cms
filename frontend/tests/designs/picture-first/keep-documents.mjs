import { createHash } from 'node:crypto';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import assert from 'node:assert/strict';

export function maryLike(header) {
  const data = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url)));
  Object.assign(data.site.identity, {page_design:'picture_first', logo_path:'/media/brand.svg'});
  for (const page of data.pages) if (page.nav_parent_id != null) page.show_in_nav = false;
  return {...data, header};
}

export async function documents(data) {
  const root = fileURLToPath(new URL('../../../', import.meta.url));
  const cacheDir = mkdtempSync(join(tmpdir(), 'pf-keep-'));
  const server = await createServer({root, base:'/folio/', envFile:false, configFile:false, cacheDir, server:{middlewareMode:true, watch:null, ws:false, hmr:false}});
  try {
    const load = path => server.ssrLoadModule('/src/'+path+'.ts');
    const {renderSitePage} = await load('designs/picture-first/site');
    const {renderNotFound} = await load('designs/picture-first/templates/not-found');
    const {drawPictureFirstExport,requiredPictureFirstPaths} = await load('features/export/pictureFirst');
    const hash = html => createHash('sha256').update(html).digest('hex');
    const href = p => '/folio'+p;
    const out = {};
    for (const mode of ['featured','own','grid']) {
      const s = structuredClone(data);
      if (mode==='own') s.pages.find(p=>p.path==='/').content.sections=[{id:'own',type:'slot_section',layout:'slot_section.gallery_strip',content:{values:{photos:[{photo:{source:'path',path:s.media.find(m=>m.width).file_path,alt:'Home study'}}]}}}];
      if (mode==='grid') s.pages.find(p=>p.template==='media'&&p.nav_parent_id!=null).content.opens_as='grid';
      for (const path of [...requiredPictureFirstPaths(s),'/absent']) {
        const input={...s,path,href,imageUrl:href};
        const drawn = path==='/absent'?{kind:'page',html:renderNotFound(input)}:await renderSitePage(input);
        assert.equal(drawn.kind,'page',drawn.reason);
        out[`${mode} site ${path}`]=hash(drawn.html);
        const exported=await drawPictureFirstExport(s,path,'https://fixture.test'+href(path));
        assert.equal(exported.status,path==='/absent'?404:200);
        out[`${mode} export ${path}`]=hash(exported.html);
      }
    }
    return out;
  } finally {await server.close();rmSync(cacheDir,{recursive:true,force:true});}
}
