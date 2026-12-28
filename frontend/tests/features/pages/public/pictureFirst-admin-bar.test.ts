import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve, dirname } from 'node:path';
import { createServer } from 'vite';
import { renderAdminBar } from '../../../../src/designs/picture-first/admin-bar.ts';
const root = resolve(import.meta.dirname, '../../../../');
const fixture = JSON.parse(readFileSync(root + '/tests/designs/fixtures/mary/cms-live.json', 'utf8'));
const bounded = async <T>(promise: Promise<T>): Promise<T> => { let timer: ReturnType<typeof setTimeout>; try { return await Promise.race([promise,new Promise<never>((_,reject)=>{timer=setTimeout(()=>reject(Error('timeout')),10000);})]); } finally { clearTimeout(timer!); } };
test('DES-SWT-3: portable bar escapes href and scopes visual rules', () => {
  const html = renderAdminBar('/admin?x="<&\'>');
  assert.ok(html.includes('href="/admin?x=&quot;&lt;&amp;&#39;&gt;"'));
  for(const value of ['aria-label="Admin"','44px','focus-visible','@media print','fm-admin-bar-room','Edit this page']) assert.ok(html.includes(value));
});
test('DES-SWT-3: actual adapter member visitor prerender preview export eligibility and insertion', {timeout:30000}, async () => {
  const cacheDir = mkdtempSync(tmpdir()+'/bar-test-');
  const modules = new Map([
    [root+'/src/features/pages/public/pictureFirstCopies', 'export const pictureFirstCopies = () => ({save() {}, read: async () => null}); export const copyFailure = () => {}'],
    [root+'/src/features/headerNav/public/api', 'export const getHeaderNavSettings = async () => ({})'],
    [root+'/src/features/footer/public/api', 'export const getFooterSettings = async () => ({show_site_name:true})'],
    [root+'/src/features/pages/public/api','export const getCmsPages = () => globalThis.__barFixture.pages'],
    [root+'/src/features/media/public/api','export const getAllMedia = () => globalThis.__barFixture.media'],
    [root+'/src/lib/ssr',"export const getSsrApiBaseUrl = () => 'http://ssr/api'"],
    [root+'/src/lib/publicPath',"export const fromSitePath = p => p; export const withBasePath = p => p; export const withoutBasePath = p => p.replace(/^\\/base/, '')"],
  ]);
  const old = process.env.CMS_EXPORT_SNAPSHOT_DIR;
  const server = await bounded(createServer({root,configFile:false,envFile:false,cacheDir,logLevel:'error',server:{middlewareMode:true,watch:null},plugins:[{name:'bar-boundaries',enforce:'pre',resolveId(id,importer){if(importer && id.startsWith('.')){const p=resolve(dirname(importer),id).replace(/\.ts$/,'');if(modules.has(p))return '\0'+p;}},load(id){return modules.get(id.slice(1));}}]}));
  try {
    (globalThis as any).__barFixture = fixture; delete process.env.CMS_EXPORT_SNAPSHOT_DIR;
    const {pictureFirstResponse} = await bounded(server.ssrLoadModule(root+'/src/features/pages/public/pictureFirst.ts'));
    const site = {...fixture.site,identity:{...fixture.site.identity,page_design:'picture_first'}};
    const astro = {locals:{siteMember:true},isPrerendered:false,url:new URL('https://example.test/about')};
    const page = fixture.pages.find((p:any)=>p.path==='/about');
    for(const path of ['/about',`/${fixture.media[0].collection}/${fixture.media[0].category}/${fixture.media[0].slug}`]) {
      const response = await bounded(pictureFirstResponse(astro,site,path)) as Response;
      assert.ok(response); const html=await bounded(response.text());
      // DES-SWT-3: the bar and its room come last, so the page itself still starts at the top.
      assert.match(html,/<div class="fm-admin-bar-room" aria-hidden="true"><\/div><nav class="fm-admin-bar"[\s\S]*<\/style><\/body>/);
      assert.ok(html.indexOf('<header') < html.indexOf('fm-admin-bar-room'));
      // The page's own link colour must not win over the bar's light text.
      assert.ok(html.includes('.fm-admin-bar .fm-admin-bar__link{'));
      assert.ok(html.includes(`href="${path === '/about' ? '/admin/pages/'+page.id : '/admin'}">Edit this page`));
    }
    for(const patch of [{locals:{}},{locals:{siteMember:false}},{locals:{siteMember:'true'}},{isPrerendered:true},{isPrerendered:undefined},{url:new URL('https://example.test/admin/preview')},{url:new URL('https://example.test/base/admin/preview/?id=123')}]) {
      const response = await bounded(pictureFirstResponse({...astro,...patch},site,'/about')) as Response;
      assert.ok(response); assert.ok(!(await bounded(response.text())).includes('fm-admin-bar'));
    }
    const demo = await bounded(pictureFirstResponse({...astro,locals:{siteMember:true,demoSignupUrl:'/signup'}},site,'/about')) as Response;
    assert.equal(demo.status,200); assert.doesNotMatch(await bounded(demo.text()), /fm-admin-bar/);
    process.env.CMS_EXPORT_SNAPSHOT_DIR='/snapshot';
    const response = await bounded(pictureFirstResponse(astro,site,'/about')) as Response;
    assert.ok(response);assert.ok(!(await bounded(response.text())).includes('fm-admin-bar'));
  } finally { if(old === undefined)delete process.env.CMS_EXPORT_SNAPSHOT_DIR;else process.env.CMS_EXPORT_SNAPSHOT_DIR=old; delete (globalThis as any).__barFixture; await bounded(server.close());rmSync(cacheDir,{recursive:true,force:true}); }
});
