import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { astro, start, root } from '../../../support/picture-first-copies.mjs';

const mary = JSON.parse(readFileSync(resolve(root, 'tests/designs/fixtures/mary/cms-live.json')));

test('DES-ONE-1: every context and every stored design value draws the same Picture First documents', {timeout: 120000}, async () => {
  const baseline = new Map();
  {
    const h = await start(false, false, []);
    try {
      h.state.pages = mary.pages; h.state.media = mary.media;
      const ex = await h.load('src/features/export/pictureFirst.ts');
      for (const context of ['cms','demo','preview','export','local']) {
        process.env.CMS_EXPORT_SNAPSHOT_DIR = ['export','local'].includes(context) ? '/fixture' : '';
        process.env.CMS_LOCAL_DEMO = String(context === 'local');
        for (const path of ex.requiredPictureFirstPaths(mary)) {
          const request = astro(h.state.host, context === 'preview' ? '/admin/preview' : path, context === 'demo' ? {demoSignupUrl:'/admin/signup'} : {});
          let first;
          for (const design of ['picture_first', 'classic', undefined]) {
            const site = structuredClone(mary.site);
            if (design === undefined) delete site.identity.page_design; else site.identity.page_design = design;
            const response = await h.respond(request, site, path);
            assert.equal(response.status, 200, path);
            const html = await response.text();
            const exported = await ex.drawPictureFirstExport({...mary, site, footer:{show_site_name:true}}, path, request.url.href);
            assert.ok(html === exported.html, `${context} ${design} CMS/export ${path}`);
            if (context === 'cms') baseline.set(path, baseline.get(path) ?? html);
            else if (!['preview','local'].includes(context)) assert.ok(html === baseline.get(path), `cms ${context} ${path}`);
            first ??= html;
            assert.ok(html === first, `${context} ${design} ${path}`);
          }
        }
      }
    } finally {await h.close();}
  }
});
