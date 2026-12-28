import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { createServer } from 'vite';
import { spawnSync } from 'node:child_process';
import { gridFixture } from '../../designs/picture-first/gallery-all-fixture.ts';

test('DES-GAL-3: actual static route enumeration and checker include grids once, with prefix; including legacy sites and local demos', { timeout: 60000 }, async () => {
  const root = resolve(import.meta.dirname, '../../..'), temp = mkdtempSync(resolve(tmpdir(), 'grid-export-'));
  const keys = ['CMS_EXPORT_SNAPSHOT_DIR', 'CMS_LOCAL_DEMO', 'CMS_EXPORT_BASE_PATH', 'CMS_EXPORT_SITE_URL']; const old = keys.map(k => process.env[k]);
  const data = gridFixture();
  const save = () => { for (const [file, value] of Object.entries({ site: { site_config: data.site }, pages: { items: data.pages }, media: { items: data.media }, manifest: { settings: { base_path: '/folio', public_site_url: 'https://static.example' } } })) writeFileSync(resolve(temp, file + '.json'), JSON.stringify(value)); };
  let vite;
  try {
    Object.assign(process.env, { CMS_EXPORT_SNAPSHOT_DIR: temp, CMS_LOCAL_DEMO: 'false', CMS_EXPORT_BASE_PATH: '/folio', CMS_EXPORT_SITE_URL: 'https://static.example' }); save();
    vite = await createServer({ root, configFile: false, envFile: false, cacheDir: resolve(temp, 'cache'), logLevel: 'error', server: { middlewareMode: true, watch: null, ws: false, hmr: false } });
    const { requiredPictureFirstPaths } = await vite.ssrLoadModule(resolve(root, 'src/features/export/pictureFirst.ts'));
    const routes = await vite.ssrLoadModule(resolve(root, 'src/features/export/routes.ts'));
    const all = () => [...routes.getExportPageStaticPaths().map(r => '/' + r.params.path), ...routes.getExportMediaCategoryStaticPaths().map(r => `/${r.params.collection}/${r.params.category}`), ...routes.getExportMediaDetailStaticPaths().map(r => `/${r.params.collection}/${r.params.category}/${r.params.slug}`)];
    const path = '/work/studies/all';
    assert.equal(all().filter(p => p === path).length, 1); assert.equal(requiredPictureFirstPaths(data).filter(p => p === path).length, 1);
    assert.ok(!all().includes('/work/empty/all')); assert.ok(!all().includes('/work/all'));
    data.media[0].slug = 'all'; save(); assert.equal(all().filter(p => p === path).length, 1); assert.equal(requiredPictureFirstPaths(data).filter(p => p === path).length, 1);
    const checked = spawnSync(process.execPath, [resolve(root, 'src/features/export/checkPictureFirst.mjs'), temp, '--include-html'], { encoding: 'utf8', timeout: 30000, env: process.env });
    assert.ifError(checked.error); assert.equal(checked.status, 0, checked.stderr);
    const result = JSON.parse(checked.stdout); assert.deepEqual(result.issues, []); assert.match(result.routes[path], /href="\/folio\/work\/studies\/study-1"/); assert.match(result.routes[path], /class="g-all"/);
    data.media[0].slug = 'study-0'; data.pages[2].published = false; save(); assert.ok(!all().includes(path)); assert.ok(!requiredPictureFirstPaths(data).includes(path));
    data.pages[2].published = true; data.site.identity.page_design = 'classic'; save(); assert.ok(all().includes(path));
    data.site.identity.page_design = 'picture_first'; process.env.CMS_LOCAL_DEMO = 'true'; save(); assert.ok(all().includes(path));
  } finally { if (vite) await vite.close(); keys.forEach((k, i) => { if (old[i] === undefined) delete process.env[k]; else process.env[k] = old[i]; }); rmSync(temp, { recursive: true, force: true }); }
});
