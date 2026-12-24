import { createHash } from 'node:crypto';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import assert from 'node:assert/strict';

import { legacyDefaultHome } from './legacy-home.ts';

export async function documents(data, reference, record = () => {}) {
  const root = reference ?? fileURLToPath(new URL('../../../', import.meta.url));
  const compare = (path, html) => !reference && path === '/' ? legacyDefaultHome(html) : html;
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
        const live = compare(path, drawn.html);
        record(`${mode} site ${path}`, live);
        out[`${mode} site ${path}`]=hash(live);
        const exported=await drawPictureFirstExport(s,path,'https://fixture.test'+href(path));
        assert.equal(exported.status,path==='/absent'?404:200);
        const snapshot = compare(path, exported.html);
        record(`${mode} export ${path}`, snapshot);
        out[`${mode} export ${path}`]=hash(snapshot);
      }
    }
    return out;
  } finally {await server.close();rmSync(cacheDir,{recursive:true,force:true});}
}
