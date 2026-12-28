import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { astro, start, root } from '../../../support/picture-first-copies.mjs';

const capsule = resolve(root, 'tests/fixtures/fmcms54-base');
const { files } = JSON.parse(readFileSync(resolve(capsule, 'provenance.json')));
const mary = JSON.parse(readFileSync(resolve(root, 'tests/designs/fixtures/mary/cms-live.json')));

test('DES-ONE-1: full site, pictures and grids keep the frozen CMS/export documents in every context', {timeout: 120000}, async () => {
  const sources = new Map();
  for (const [path, entry] of Object.entries(files)) {
    const bytes = readFileSync(resolve(capsule, entry.file));
    assert.equal(createHash('sha256').update(bytes).digest('hex'), entry.sha256);
    const file = resolve(root, '..', path);
    if (!path.startsWith('frontend/src/features/')) assert.deepEqual(bytes, readFileSync(file));
    sources.set(file, bytes.toString());
  }
  const baseline = new Map();
  for (const frozen of [true, false]) {
    const h = await start(false, false, frozen ? [{name:'base-source', enforce:'pre', load(id){return sources.get(id.split('?')[0]);}}] : []);
    try {
      h.state.pages = mary.pages; h.state.media = mary.media;
      const ex = await h.load('src/features/export/pictureFirst.ts');
      for (const context of frozen ? ['cms'] : ['cms','demo','preview','export','local']) {
        process.env.CMS_EXPORT_SNAPSHOT_DIR = ['export','local'].includes(context) ? '/fixture' : '';
        process.env.CMS_LOCAL_DEMO = String(context === 'local');
        for (const path of ex.requiredPictureFirstPaths(mary)) {
          const request = astro(h.state.host, context === 'preview' ? '/admin/preview' : path, context === 'demo' ? {demoSignupUrl:'/admin/signup'} : {});
          let first;
          for (const design of frozen ? ['picture_first'] : ['picture_first', 'classic', undefined]) {
            const site = structuredClone(mary.site);
            if (design === undefined) delete site.identity.page_design; else site.identity.page_design = design;
            const response = await h.respond(request, site, path);
            assert.equal(response.status, 200, path);
            const html = await response.text();
            const exported = await ex.drawPictureFirstExport({...mary, site, footer:{show_site_name:true}}, path, request.url.href);
            assert.ok(html === exported.html, `${context} ${design} CMS/export ${path}`);
            if (frozen) baseline.set(path, html);
            else if (!['preview','local'].includes(context)) assert.ok(html === baseline.get(path), `base ${path}`);
            first ??= html;
            assert.ok(html === first, `${context} ${design} ${path}`);
          }
        }
      }
    } finally {await h.close();}
  }
});
