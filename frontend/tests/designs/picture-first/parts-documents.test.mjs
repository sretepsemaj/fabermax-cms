import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync, readFileSync} from 'node:fs';
import {frozenSources} from './document-server.mjs';
import {legacyDefaultHome} from './legacy-home.ts';
import {partDocuments} from './parts-documents.mjs';
import {fromCms} from '../../../src/designs/picture-first/cms.ts';
import {homeHeader,sharedHeader,addressLogo} from '../../../src/designs/picture-first/parts/header/index.ts';
import {applyHeaderStyles} from '../../../src/designs/picture-first/parts/header/settings.ts';
import {pageContext} from '../../../src/designs/picture-first/templates/page-head.ts';
import {SCREENS} from '../../../src/designs/picture-first/screens/screens.ts';

test('DES-ONE-3 frozen inventories keep renderer provenance, not renderer source', () => {
  const name = 'frontend/src/features/pages/public/components/CmsPageRenderer.astro';
  for (const stage of [40, 41, 42]) {
    const frozen = new URL(`../../fixtures/fmcms${stage}-base/`, import.meta.url);
    const {files} = JSON.parse(readFileSync(new URL('provenance.json', frozen)));
    assert.match(files[name], /^[a-f0-9]{64}$/);
    for (const path of Object.keys(files).filter(p => p.includes('/public/') && p.endsWith('.astro'))) {
      assert.equal(existsSync(new URL(`files/${path}.txt`, frozen)), false, path);
    }
  }
});

// Keep every pre-extraction hash. For non-preserved settings, change only the
// composed header, its settings sheet and the two authorized door rules in
// the independently rendered expectation. Other bytes must match exactly.
test('DES-PRT-2: complete Vite site and export documents match the untouched base and authorized parts', {timeout:120000}, async () => {
    const frozen=new URL('../../fixtures/fmcms41-base/',import.meta.url);
    const reference=frozenSources(frozen,'3417514a1d7a9485172ea912577ec7771a71b4aa');
    const base=new Map();
    const hashes=await partDocuments({reference,recordDocument:(label,key,html)=>base.set(label+' '+key,html)});
    assert.deepEqual(hashes,JSON.parse(readFileSync(new URL('../../fixtures/fmcms40-base/documents.json', import.meta.url))));
    await partDocuments({recordDocument:(label,key,html,d)=>{
      let old=base.get(label+' '+key);const href=p=>'/folio'+p;
      let path=key==='legacy'?'/about/contact':key.slice(key.indexOf(' ')+1);
      const site=addressLogo(fromCms(d.site,d.pages,d.media,d.header).site,key==='legacy'?undefined:href);
      const original=old.match(/<header\b[^]*?<\/header>/)[0];
      const symbol=original.match(/<a class="g-view" href="\/folio([^"]+)" aria-label="([^"]+)"/);
      const grid=symbol?{href:symbol[1],all:symbol[2]==='View all pictures'}:undefined;
      if(path.endsWith('/all')&&grid)path=grid.href;
      const header=path==='/'?homeHeader(site):sharedHeader(site,path,grid);
      old=old.replace(original,()=>pageContext(header,{href}));
      if(key!=='legacy')old=applyHeaderStyles(old,site);
      if(path==='/' && label.startsWith('doors/')){
        old=old.replace('.h-door { min-width: 0; overflow-wrap: anywhere; }','.h-door { min-width: 0; overflow-wrap: anywhere; text-align: center; }\n.g-body .h-door h2 a { color: inherit; }')
          .replace(/@media \(min-width: 600px\) (\{ \.h-door-list [^\n]+\})/,(_,rule)=>SCREENS.filter(s=>['tablet','sideways'].includes(s.name)).map(s=>`@media ${s.query} ${rule}`).join('\n'));
      }
      assert.ok((path==='/' ? legacyDefaultHome(html) : html)===old,label+' '+key+' complete composition');
    }});
});
