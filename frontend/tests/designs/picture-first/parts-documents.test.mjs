import test from 'node:test';
import assert from 'node:assert/strict';
import {cpSync, readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {legacyDefaultHome} from './legacy-home.ts';
import {partDocuments} from './parts-documents.mjs';
import {fromCms} from '../../../src/designs/picture-first/cms.ts';
import {homeHeader,sharedHeader,addressLogo} from '../../../src/designs/picture-first/parts/header/index.ts';
import {applyHeaderStyles} from '../../../src/designs/picture-first/parts/header/settings.ts';
import {pageContext} from '../../../src/designs/picture-first/templates/page-head.ts';
import {SCREENS} from '../../../src/designs/picture-first/screens/screens.ts';

// Keep every pre-extraction hash. For non-preserved settings, change only the
// composed header, its settings sheet and the two authorized door rules in
// the independently rendered expectation. Other bytes must match exactly.
test('DES-PRT-2: complete Vite site and export documents match the untouched base and authorized parts', {timeout:120000}, async () => {
  const tmp=mkdtempSync('/tmp/parts-base-'),root=join(tmp,'frontend');
  try {
    cpSync(new URL('../../../src',import.meta.url),join(root,'src'),{recursive:true});
    const frozen=new URL('../../fixtures/fmcms41-base/',import.meta.url);
    const {files}=JSON.parse(readFileSync(new URL('provenance.json',frozen)));
    for(const name of Object.keys(files).filter(n=>n.startsWith('frontend/'))){const path=join(tmp,name);mkdirSync(dirname(path),{recursive:true});writeFileSync(path,readFileSync(new URL('files/'+name+'.txt',frozen)));}
    const base=new Map();
    const hashes=await partDocuments({root,recordDocument:(label,key,html)=>base.set(label+' '+key,html)});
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
  } finally {rmSync(tmp,{recursive:true,force:true});}
});
