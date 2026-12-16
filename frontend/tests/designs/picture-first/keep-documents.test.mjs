import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,mkdtempSync,cpSync,mkdirSync,rmSync} from 'node:fs';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {maryLike,documents} from './keep-documents.mjs';

test('DES-KEEP-1 complete Vite documents after the operator command', {timeout:120000},async()=>{
  const tmp=mkdtempSync('/tmp/kept-docs-'),backend=join(tmp,'backend');
  try {
    cpSync(new URL('../../../../backend/',import.meta.url),backend,{recursive:true,filter:p=>!p.includes('/data/')&&!p.includes('__pycache__')});
    const input=join(tmp,'input.json'),output=join(tmp,'stored.json');
    writeFileSync(input,JSON.stringify(maryLike()));mkdirSync(join(tmp,'home'));
    const run=spawnSync('python',[new URL('../../support/keep-db.py',import.meta.url).pathname,input,output,backend],{cwd:tmp,encoding:'utf8',timeout:30000,env:{...process.env,PYTHONPATH:backend,PYTHONDONTWRITEBYTECODE:'1',DATA_DIR:join(tmp,'data'),DATABASE_URL:'sqlite:///'+join(tmp,'test.db'),HOME:join(tmp,'home'),XDG_CACHE_HOME:join(tmp,'cache'),ASTRO_TELEMETRY_DISABLED:'1'}});
    assert.equal(run.status,0,run.stderr);assert.match(run.stdout,/2 changes/);
    assert.deepEqual(await documents(JSON.parse(readFileSync(output))),JSON.parse(readFileSync(new URL('../../fixtures/fmcms41-base/documents.json',import.meta.url))));
  } finally {rmSync(tmp,{recursive:true,force:true});}
});
