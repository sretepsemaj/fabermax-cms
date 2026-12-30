import {test} from 'node:test';
import assert from 'node:assert/strict';
import {cpSync,mkdtempSync,mkdirSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';

test('DES-LOOK-1..3 compiled site/header forms, real save actions and live/preview header loading',{timeout:180000},()=>{
 const temp=mkdtempSync(resolve(tmpdir(),'own-look-admin-'));
 try{
  cpSync(fileURLToPath(new URL('../../../',import.meta.url)),resolve(temp,'frontend'),{recursive:true});
  for(const folder of ['home','vite'])mkdirSync(resolve(temp,folder));
  const result=spawnSync(process.execPath,[fileURLToPath(new URL('./own-look-admin-run.mjs',import.meta.url))],{encoding:'utf8',timeout:170000,maxBuffer:16*1024*1024,env:{...process.env,LOOK_TEST_ROOT:temp,ASTRO_TELEMETRY_DISABLED:'1',HOME:resolve(temp,'home'),VITE_CACHE_DIR:resolve(temp,'vite'),CMS_EXPORT_SNAPSHOT_DIR:'',CMS_LOCAL_DEMO:''}});
  assert.ifError(result.error);assert.equal(result.status,0,result.stdout+'\n'+result.stderr);
 }finally{rmSync(temp,{recursive:true,force:true});}
});
