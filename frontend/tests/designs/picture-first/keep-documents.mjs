import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { documentServer } from './document-server.mjs';
import assert from 'node:assert/strict';

export async function documents(data, check) {
  const cacheDir = mkdtempSync(join(tmpdir(), 'pf-keep-'));
  const server = await documentServer(cacheDir);
  try {
    const load = path => server.ssrLoadModule('/src/'+path+'.ts');
    const {renderSitePage} = await load('designs/picture-first/site');
    const {renderNotFound} = await load('designs/picture-first/templates/not-found');
    const {drawPictureFirstExport,requiredPictureFirstPaths} = await load('features/export/pictureFirst');
    const href = p => '/folio'+p;
    for (const mode of ['featured','own','grid']) {
      const s = structuredClone(data);
      if (mode==='own') s.pages.find(p=>p.path==='/').content.sections=[{id:'own',type:'slot_section',layout:'slot_section.gallery_strip',content:{values:{photos:[{photo:{source:'path',path:s.media.find(m=>m.width).file_path,alt:'Home study'}}]}}}];
      if (mode==='grid') s.pages.find(p=>p.template==='media'&&p.nav_parent_id!=null).content.opens_as='grid';
      for (const path of [...requiredPictureFirstPaths(s),'/absent']) {
        const input={...s,path,href,imageUrl:href};
        const drawn = path==='/absent'?{kind:'page',html:renderNotFound(input)}:await renderSitePage(input);
        assert.equal(drawn.kind,'page',drawn.reason);
        check(drawn.html, `${mode} live ${path}`);
        const exported=await drawPictureFirstExport(s,path,'https://fixture.test'+href(path));
        assert.equal(exported.status,path==='/absent'?404:200);
        check(exported.html, `${mode} export ${path}`);
      }
    }
  } finally {await server.close();rmSync(cacheDir,{recursive:true,force:true});}
}
