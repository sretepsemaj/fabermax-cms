import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, readFileSync, writeFileSync, mkdtempSync, mkdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { documents } from './keep-documents.mjs';
import { readingFixture } from './content-reading-fixture.ts';
import { lookFixture } from './parts/look-fixture.mjs';

test('DES-KEEP-1 partial footer options draw the simple footer in live and export documents', {timeout:120000}, async () => {
  const data = lookFixture();
  for (const enabled of [true, false]) {
    data.footer = {show_site_name:true, enabled, content:{}};
    await documents(data, html => assert.match(html, /<footer class="s-foot"/));
  }
});

for (const configured of [false, true])
 test(`DES-KEEP-1 saved menu and footer after keep command, configured=${configured}`, {timeout:120000}, async () => {
  const tmp = mkdtempSync('/tmp/kept-docs-');
  const backend = join(tmp,'backend');
  try {
    cpSync(fileURLToPath(new URL('../../../backend/app', import.meta.url)),join(backend,'app'),{recursive:true});
    const {original, data: split} = readingFixture();
    for (const [index, before] of [original, split].entries()) {
      before.site.identity.page_design = 'picture_first';
      for (const page of before.pages) delete page.show_children_as_dropdown;
      if (configured) {
        before.header = {layout_preset:'picture-first',sticky:false};
        const parents = new Set(before.pages.map(p => p.nav_parent_id));
        for (const p of before.pages) p.show_children_as_dropdown = !parents.has(p.id);
        before.footer = {enabled:false,layout_preset:'centered_v2',show_site_name:index === 0,
          content_width:'wide',show_logo:true,show_page_links:false,show_custom_links:true,show_social_links:true,
          content:{tagline:'Stored footer words',custom_links:[{id:'visit',label:'Visit',href:'/visit',target:'blank'}],
            social_links:[{id:'social',platform:'social',label:'Studio',href:'https://example.org'}],copyright:{mode:'custom',text:'Reserved'}}};
      }
      const dbDir = join(tmp, `site-${index}`);
      mkdirSync(dbDir);
      const input = join(dbDir,'input.json'), output = join(dbDir,'stored.json');
      writeFileSync(input, JSON.stringify(before));
      const run = spawnSync('python', [new URL('../support/keep-db.py',import.meta.url).pathname,input,output,backend], {
        cwd:dbDir, encoding:'utf8', timeout:30000, env:{...process.env, HOME:tmp, ASTRO_TELEMETRY_DISABLED:'1', PYTHONPATH:backend, PYTHONDONTWRITEBYTECODE:'1', DATA_DIR:dbDir, DATABASE_URL:'sqlite:///'+join(dbDir,'test.db')},
      });
      assert.equal(run.status, 0, run.stderr);
      const kept = JSON.parse(readFileSync(output));
      const parents = new Set(before.pages.map(p => p.nav_parent_id));
      for (const p of kept.pages) assert.equal(p.show_children_as_dropdown, !parents.has(p.id));
      if (!configured) assert.deepEqual(kept.pages.map(({show_children_as_dropdown, ...p}) => p), before.pages);
      else {
        assert.deepEqual(kept.pages,before.pages);
        for (const key of ['custom_links','social_links','copyright']) assert.deepEqual(kept.footer.content[key],before.footer.content[key]);
        assert.equal(kept.footer.layout_preset,'picture-first');
      }
      // Compare the fully persisted settings to a current simple-chrome site with
      // the intended flat menu, not to output from a different renderer.
      const simple = structuredClone(before);
      simple.header = {layout_preset:'picture-first',sticky:false};
      simple.footer = {show_site_name:before.footer?.show_site_name ?? true};
      for (const page of simple.pages) page.show_children_as_dropdown = !parents.has(page.id);
      for (const logo of [false,true]) {
        if (logo) for (const d of [simple,kept]) d.site.identity.logo_path = '/media/brand.svg';
        const control = new Map();
        await documents(simple, (html,key) => control.set(key,html));
        await documents(kept, (html,key) => {
          assert.ok(html === control.get(key), key);
          control.delete(key);
          const header = html.match(/<header\b[^]*?<\/header>/)?.[0];
          assert.ok(header);
          if (logo) assert.ok(header.includes('/folio/media/brand.svg'));
          assert.match(html, /<footer class="s-foot"/);
          assert.doesNotMatch(html, />Stored footer words</);
        });
        assert.equal(control.size,0);
      }
    }
  } finally { rmSync(tmp,{recursive:true,force:true}); }
});
