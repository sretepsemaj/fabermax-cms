import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdtempSync, mkdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { resolve, join, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { createServer } from 'node:http';
import { chromium } from 'playwright';
import { bounded } from '../../../designs/picture-first/screens/screen-helper.ts';
import { countPictureSections } from '../../../../src/features/pages/sections/core/pictureSections.ts';

// Following page-title-editor: compiled feature-level EditPage, not a substitute picker.
test('DES-ORD-1 DES-TTL-1: real editor capacity, guards, undo, legacy editing and Classic', { timeout: 180000 }, async () => {
  const tmp = mkdtempSync('/tmp/picture-limit-editor-'), root = join(tmp, 'frontend');
  cpSync(fileURLToPath(new URL('../../../../', import.meta.url)), root, { recursive: true, filter: p => !['node_modules', 'dist', '.astro', '.git'].includes(p.split('/').at(-1)!) });
  mkdirSync(join(tmp, 'home')); mkdirSync(join(root, '.limit-src/pages'), { recursive: true });
  cpSync(new URL('./picture-editor.astro.txt', import.meta.url), join(root, '.limit-src/pages/[case].astro'));
  writeFileSync(join(root, '.limit-src/settings.ts'), `import {editorDrawingBackend} from '../tests/support/editor-drawing.mjs';const seen=new Set();export async function loadAdminSiteConfig(Astro){if(!(Astro.request instanceof Request))throw Error('Real request required');const p=Astro.url.pathname;if(seen.has(p))throw Error('Settings loaded twice');seen.add(p);const site=editorDrawingBackend();return {...site,identity:{...site.identity,page_design:p.startsWith('/pf-')?'picture_first':'classic'}};}`);
  writeFileSync(join(root, '.limit.config.mjs'), `import {resolve,dirname} from 'node:path';const target=resolve('src/features/siteConfig/admin/ssr');export default {output:'static',srcDir:'.limit-src',publicDir:'.empty',outDir:'.limit-dist',vite:{cacheDir:${JSON.stringify(join(tmp, 'cache'))},plugins:[{name:'offline-settings',enforce:'pre',resolveId(id,importer){if(importer&&(id.startsWith('.')||id.startsWith('/'))&&resolve(dirname(importer.split('?')[0]),id).replace(/\\.ts$/,'')===target)return resolve('.limit-src/settings.ts');}}]}};`);
  const env = { ...process.env, ASTRO_TELEMETRY_DISABLED: '1', HOME: join(tmp, 'home'), XDG_CACHE_HOME: join(tmp, 'cache') };
  const dist = join(root, '.limit-dist');
  const server = createServer((req, res) => {
    try {
      let path = new URL(req.url!, 'http://localhost').pathname; if (path.endsWith('/')) path += 'index.html';
      const file = resolve(dist, '.' + path); assert.ok(file.startsWith(dist + '/'));
      const body = readFileSync(file);
      res.writeHead(200, { 'Content-Type': extname(file) === '.js' ? 'text/javascript' : extname(file) === '.css' ? 'text/css' : 'text/html' }); res.end(body);
    } catch { res.writeHead(404); res.end(); }
  });
  server.requestTimeout = 5000; server.headersTimeout = 5000;
  let browser: Awaited<ReturnType<typeof chromium.launch>> | undefined;
  try {
    const build = spawnSync(process.execPath, [join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))), 'astro.js'), 'build', '--config', '.limit.config.mjs'], { cwd: root, env, timeout: 120000, encoding: 'utf8', maxBuffer: 10 * 1024 * 1024 });
    assert.ifError(build.error); assert.equal(build.status, 0, build.stdout + build.stderr);
    await bounded(new Promise<void>((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); }), 'listen');
    const origin = 'http://127.0.0.1:' + (server.address() as { port: number }).port;
    browser = await chromium.launch({ timeout: 10000 });
    const context = await bounded(browser.newContext(), 'context'); context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(10000);
    const page = await bounded(context.newPage(), 'page'), errors: string[] = []; page.on('pageerror', e => errors.push(e.message));
    await bounded(page.route('**/*', r => new URL(r.request().url()).origin === origin ? r.continue() : r.abort()), 'offline');
    const scene = '[data-section-editor-card][data-section-id="scenes"] [data-slot-value="sections"]';
    const addScene = () => page.locator(scene + ' > [data-slot-list-action="add"]');
    const click = (selector: string) => bounded(page.locator(selector).first().evaluate((e: HTMLElement) => e.click()), selector);
    const content = () => bounded(page.locator('#contentJson').evaluate((e: HTMLTextAreaElement) => JSON.parse(e.value)), 'saved content');
    const option = (value: string) => bounded(page.locator('[data-template-select]').evaluate((e: HTMLSelectElement, value) => {
      const o = [...e.options].find(o => o.value === value); if (!o) throw Error('Missing option ' + value); return o.disabled;
    }, value), 'option state');
    const fill = (selector: string, value: string) => bounded(page.locator(selector).first().evaluate((e: HTMLInputElement, value) => { e.value = value; e.dispatchEvent(new Event('input', { bubbles: true })); }, value), 'field edit');
    const choose = (value: string) => bounded(page.locator('[data-template-select]').evaluate((e: HTMLSelectElement, value) => { e.value = value; e.dispatchEvent(new Event('change', { bubbles: true })); }, value), 'choose');
    for (const design of ['pf', 'classic']) for (const template of ['content', 'contact']) for (const count of [4, 3, 5]) {
      await page.goto(`${origin}/${design}-${template}-${count}/`, { waitUntil: 'load', timeout: 10000 });
      await page.waitForFunction(() => document.querySelector('[data-page-sections-editor]')?.getAttribute('data-initialized') === 'true', null, { timeout: 5000 });
      assert.equal(await page.locator('[data-template-all]').count(), design === 'pf' ? 0 : 1);
      await bounded(page.evaluate(() => { document.querySelectorAll('details').forEach(e => e.open = true); const all = document.querySelector<HTMLInputElement>('[data-template-all]'); if (all) { all.checked = true; all.dispatchEvent(new Event('change', { bubbles: true })); } }), 'Classic Show all');
      const limited = design === 'pf' && count >= 4;
      assert.equal(countPictureSections((await content()).sections), count, 'contact photo excluded');
      const pictureOptions = ['slot:slot_section.feature_split', 'slot:slot_section.picture_scenes', ...(template === 'content' ? ['type:image_link_text', 'type:content_hero'] : [])];
      for (const value of pictureOptions) assert.equal(await option(value), limited, `${design}/${template}/${count} ${value}`);
      for (const value of ['slot:slot_section.text', 'slot:slot_section.contact_visit']) assert.equal(await option(value), false);
      assert.equal(await bounded(addScene().isDisabled(), 'scene state'), limited);
      if (limited) {
        assert.ok((await bounded(page.locator('[data-page-sections-editor]').innerText(), 'visible note')).includes('This page already has four picture sections'));
        const before = await content();
        await bounded(addScene().evaluate(e => e.dispatchEvent(new MouseEvent('click', { bubbles: true }))), 'scene guard');
        assert.deepEqual(await content(), before);
        await choose('slot:slot_section.feature_split');
        await bounded(page.locator('[data-add-page-section]').evaluate(e => e.dispatchEvent(new MouseEvent('click', { bubbles: true }))), 'picker guard');
        assert.deepEqual(await content(), before);
        // Populating an existing, previously empty photo cannot evade the whole-page limit.
        await fill('[data-section-id="empty"] [data-section-image-field="path"]', '/media/new.webp');
        assert.equal(countPictureSections((await content()).sections), count);
        if (template === 'content') {
          await fill('[data-section-id="hero"] [data-section-image-field="path"]', '/media/new.webp');
          assert.equal(countPictureSections((await content()).sections), count);
        }
        // A layout change cannot turn a contact photo into a fifth story picture.
        await bounded(page.locator('[data-section-id="contact"] [data-section-layout-select]').evaluate((e: HTMLSelectElement) => {
          e.value = 'slot_section.feature_split'; e.dispatchEvent(new Event('change', { bubbles: true }));
        }), 'layout guard');
        assert.equal(countPictureSections((await content()).sections), count);
        assert.equal((await content()).sections.find((s: any) => s.id === 'contact').layout, 'slot_section.contact_visit');
        await fill('[data-section-id="first"] [data-slot-value="story"] textarea', 'Legacy page remains editable');
        assert.ok(JSON.stringify(await content()).includes('Legacy page remains editable'));
        assert.equal((await content()).show_page_header, false);
        if (count === 4) {
          await click('[data-section-id="first"] [data-section-delete]');
          assert.equal(await option('slot:slot_section.feature_split'), false);
          assert.equal(await bounded(addScene().isDisabled(), 'reenabled scene'), false);
          await click('[data-section-undo]');
          assert.equal(await option('slot:slot_section.feature_split'), true);
          assert.equal(await bounded(addScene().isDisabled(), 'undo scene'), true);
          await click(scene + ' [data-slot-list-action="remove"]');
          assert.equal(await option('slot:slot_section.picture_scenes'), false);
          await bounded(addScene().evaluate((e: HTMLElement) => e.click()), 'replace removed scene');
          assert.equal(await option('slot:slot_section.picture_scenes'), true);
        }
        // Nonpicture additions remain usable, including another contact with a photo.
        await choose('slot:slot_section.contact_visit'); await click('[data-add-page-section]');
        await fill('[data-section-editor-card][data-active="true"] [data-section-image-field="path"]', '/media/contact.webp');
        assert.equal(countPictureSections((await content()).sections), count);
      } else {
        if (design === 'pf') {
          // Hydrating a multi-part default is checked as one whole-page change too.
          await bounded(page.locator(scene).evaluate(list => {
            const item = list.querySelector<HTMLTemplateElement>(':scope > template')!;
            const items = list.querySelector(':scope > [data-slot-items]')!;
            items.append(item.content.cloneNode(true), item.content.cloneNode(true));
            list.closest('[data-page-sections-editor]')!.dispatchEvent(new Event('input', { bubbles: true }));
          }), 'multi-part guard');
          assert.equal(countPictureSections((await content()).sections), 3);
          await fill('[data-section-id="empty"] [data-section-image-field="path"]', '/media/new.webp');
          assert.equal(countPictureSections((await content()).sections), 4);
          assert.equal(await option('slot:slot_section.feature_split'), true);
          await fill('[data-section-id="empty"] [data-section-image-field="path"]', '');
          assert.equal(await option('slot:slot_section.feature_split'), false);
        }
        await bounded(addScene().evaluate((e: HTMLElement) => e.click()), 'add scene');
        assert.equal(countPictureSections((await content()).sections), count + 1);
        assert.equal(await bounded(addScene().isDisabled(), 'new limit'), design === 'pf');
      }
    }
    assert.deepEqual(errors, []); await bounded(context.close(), 'context cleanup');
  } finally {
    if (browser) await bounded(browser.close(), 'browser cleanup');
    server.closeAllConnections(); if (server.listening) await bounded(new Promise<void>((resolve, reject) => server.close(e => e ? reject(e) : resolve())), 'server cleanup');
    rmSync(tmp, { recursive: true, force: true });
  }
});
