// Compile the real EditPage with backend layout metadata. Only settings and the update API are faked.
import assert from 'node:assert/strict';
import { cpSync, mkdtempSync, mkdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { resolve, join, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import * as pw from 'playwright';
import { createServer } from 'vite';
import { bounded } from '../designs/picture-first/screens/screen-helper.ts';

export async function withDrawsEditor(fixture, run, { styled = false, mediaFixtures, siteConfig = {}, initialPages = {} } = {}) {
  const tmp = mkdtempSync('/tmp/draws-editor-'), root = join(tmp, 'frontend'), backend = join(tmp, 'backend');
  const env = { ...process.env, ASTRO_TELEMETRY_DISABLED: '1', HOME: join(tmp, 'home'), XDG_CACHE_HOME: join(tmp, 'cache'), VITE_CACHE_DIR: join(tmp, 'cache/vite'), PYTHONPATH: backend };
  const state = {}; globalThis.__drawEditor = state;
  let vite, browser;
  try {
    cpSync(new URL('../../', import.meta.url), root, { recursive: true, filter: p => !['node_modules','dist','.astro','.git'].includes(p.split('/').at(-1)) });
    cpSync(new URL('../../../backend/app', import.meta.url), join(backend, 'app'), {recursive:true});
    mkdirSync(env.HOME); mkdirSync(join(root, '.offer-src/pages'), {recursive:true});
    cpSync(fixture, join(root, '.offer-src/pages/[case].astro'));
    if (mediaFixtures) cpSync(mediaFixtures, join(root, '.empty/media'), {recursive:true});
    const exported = spawnSync('python', ['-c', `from dataclasses import asdict\nimport json\nfrom app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS\nfrom app.cms.slot_layouts.html import compile_layout\nprint(json.dumps([{**asdict(l),'slots':compile_layout(l.source).slots} for l in BUILTIN_LAYOUTS.values()]))`], {cwd:backend, env, encoding:'utf8', timeout:15000});
    assert.equal(exported.status, 0, exported.stderr);
    const layouts = JSON.parse(exported.stdout);
    writeFileSync(join(root, '.offer-src/layouts.json'), exported.stdout);
    writeFileSync(join(root, '.offer-src/settings.ts'), `import {readFileSync} from 'node:fs';const seen=new Set();export async function loadAdminSiteConfig(Astro){if(!(Astro.request instanceof Request))throw Error('Real request required');const p=Astro.url.pathname;if(seen.has(p))throw Error('Loaded twice');seen.add(p);const site=JSON.parse(readFileSync('.offer-src/site.json','utf8'));return {...site,identity:{...site.identity,site_name:'Offline',page_design:p.startsWith('/pf-')?'picture_first':'classic'},seo_defaults:{}};}`);
    writeFileSync(join(root, '.offer.config.mjs'), `import {resolve,dirname} from 'node:path';import tailwind from '@tailwindcss/vite';const target=resolve('src/features/siteConfig/admin/ssr');export default {output:'static',srcDir:'.offer-src',publicDir:'.empty',outDir:'.offer-dist',vite:{cacheDir:${JSON.stringify(env.VITE_CACHE_DIR)},plugins:[${styled ? 'tailwind(),' : ''}{name:'offline-settings',enforce:'pre',resolveId(id,importer){if(importer&&(id.startsWith('.')||id.startsWith('/'))&&resolve(dirname(importer.split('?')[0]),id).replace(/\\.ts$/,'')===target)return resolve('.offer-src/settings.ts');}}]}};`);
    const persisted = structuredClone(initialPages);
    const buildEditor = () => {
      writeFileSync(join(root, '.offer-src/site.json'), JSON.stringify(siteConfig));
      writeFileSync(join(root, '.offer-src/dropdown.json'), JSON.stringify(persisted));
      const cli = join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))), 'astro.js');
      const build = spawnSync(process.execPath, [cli, 'build', '--config', '.offer.config.mjs'], {cwd:root, env, timeout:120000, encoding:'utf8', maxBuffer:16*1024*1024});
      assert.ifError(build.error); assert.equal(build.status, 0, build.stdout + build.stderr);
    };
    buildEditor();
    const api = join(root, 'src/features/pages/admin/api');
    vite = await bounded(createServer({root, configFile:false, envFile:false, cacheDir:join(tmp,'action-cache'), logLevel:'error', server:{middlewareMode:true, watch:null, ws:false, hmr:false}, plugins:[{
      name:'offline-api', enforce:'pre', resolveId(id, importer) {
        if (importer && id.startsWith('.') && resolve(dirname(importer),id).replace(/\.ts$/,'') === api) return '\0page-api';
      }, load(id) { if (id === '\0page-api') return 'export async function getAdminPage(){return globalThis.__drawEditor.current}export async function updateAdminPage(id,payload){globalThis.__drawEditor.saved=payload;return payload}'; }
    }]}), 'vite');
    const { POST } = await bounded(vite.ssrLoadModule('/src/pages/admin/action/pages/update.ts'), 'action');
    browser = await (pw.chromium ?? pw.default?.chromium).launch({headless:true, timeout:10000, env, args:['--no-sandbox']});
    const context = await bounded(browser.newContext(), 'context'); context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(10000);
    const dist = join(root, '.offer-dist');
    await bounded(context.route('**/*', async route => {
      const u = new URL(route.request().url()), path = u.pathname.endsWith('/') ? u.pathname+'index.html' : u.pathname;
      const file = resolve(dist, '.'+path);
      let body;
      try { assert.equal(u.origin,'http://fixture.test'); assert.ok(file.startsWith(dist+'/')); body = readFileSync(file); }
      catch { return route.fulfill({status:404,body:''}); }
      return route.fulfill({body, contentType:({'.js':'text/javascript','.css':'text/css','.webp':'image/webp'})[extname(file)] ?? 'text/html'});
    }), 'offline routes');
    const page = await bounded(context.newPage(), 'page'), errors = []; page.on('pageerror', e => errors.push(e.message));
    async function submit(template, requireValid = false) {
      const { entries, blocked } = await bounded(page.evaluate(() => {
        const form = document.querySelector('form[action="/admin/action/pages/update"]');
        let blocked;
        form.addEventListener('submit', e => { blocked = e.defaultPrevented; e.preventDefault(); }, {once:true});
        form.dispatchEvent(new Event('submit', {bubbles:true, cancelable:true}));
        return { entries:[...new FormData(form).entries()], blocked };
      }), 'submit');
      if (requireValid) assert.equal(blocked, false, 'editor accepted the submit');
      const body = new FormData(); for (const [k,v] of entries) body.append(k,v);
      state.current = {id:18,template}; state.saved = null;
      await bounded(POST({request:new Request('http://fixture.test',{method:'POST',body}), url:new URL('http://fixture.test'), redirect:(p,s)=>new Response(null,{status:s,headers:{location:p}})}), 'action');
      assert.ok(state.saved); assert.equal(state.saved.title,'Editor'); assert.equal(state.saved.seo_title,'SEO'); return state.saved.content;
    }
    await run({page, submit, layouts, state, persisted, buildEditor});
    assert.deepEqual(errors, []); await bounded(context.close(), 'context close');
  } finally {
    if (browser) await bounded(browser.close(), 'browser close');
    if (vite) await bounded(vite.close(), 'vite close');
    delete globalThis.__drawEditor; rmSync(tmp, {recursive:true,force:true});
  }
}
