import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, mkdtempSync, cpSync, mkdirSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { documents } from './keep-documents.mjs';
import { readingFixture } from './content-reading-fixture.ts';

const frozen = new URL('../../fixtures/fmcms41-base/', import.meta.url);
function referenceRoot(tmp) {
  const {baseCommit, files} = JSON.parse(readFileSync(new URL('provenance.json', frozen)));
  assert.equal(baseCommit, '3417514a1d7a9485172ea912577ec7771a71b4aa');
  const root = join(tmp, 'frontend');
  cpSync(new URL('../../../src', import.meta.url), join(root, 'src'), {recursive:true});
  for (const [name, digest] of Object.entries(files)) {
    const bytes = readFileSync(new URL(`files/${name}.txt`, frozen));
    assert.equal(createHash('sha256').update(bytes).digest('hex'), digest, name);
    if (!name.startsWith('frontend/')) continue;
    const path = join(tmp, name);
    mkdirSync(dirname(path), {recursive:true});
    writeFileSync(path, bytes);
  }
  return root;
}

test('DES-KEEP-1 complete Vite documents after the operator command', {timeout:120000}, async () => {
  const tmp = mkdtempSync('/tmp/kept-docs-');
  const backend = fileURLToPath(new URL('../../../../backend/', import.meta.url));
  try {
    const reference = referenceRoot(tmp);
    const {original, data: split} = readingFixture();
    for (const [index, before] of [original, split].entries()) {
      before.site.identity.page_design = 'picture_first';
      for (const page of before.pages) delete page.show_children_as_dropdown;
      const dbDir = join(tmp, `site-${index}`);
      mkdirSync(dbDir);
      const input = join(dbDir,'input.json'), output = join(dbDir,'stored.json');
      writeFileSync(input, JSON.stringify(before));
      const run = spawnSync('python', [new URL('../../support/keep-db.py',import.meta.url).pathname,input,output,backend], {
        cwd:dbDir, encoding:'utf8', timeout:30000, env:{...process.env, PYTHONPATH:backend, PYTHONDONTWRITEBYTECODE:'1', DATA_DIR:dbDir, DATABASE_URL:'sqlite:///'+join(dbDir,'test.db')},
      });
      assert.equal(run.status, 0, run.stderr);
      const kept = JSON.parse(readFileSync(output));
      const parents = new Set(before.pages.map(p => p.nav_parent_id));
      for (const p of kept.pages) assert.equal(p.show_children_as_dropdown, !parents.has(p.id));
      assert.deepEqual(kept.pages.map(({show_children_as_dropdown, ...p}) => p), before.pages);
      for (const logo of [false,true]) {
        if (logo) for (const d of [before,kept]) d.site.identity.logo_path = '/media/brand.svg';
        const expected = new Map();
        await documents(before, reference, (key,html) => expected.set(key,html));
        const hashes = await documents(kept, undefined, (key,html) => {
          assert.ok(html === expected.get(key), key+' differs from 3417514a');
          expected.delete(key);
        });
        assert.equal(expected.size, 0);
        if (!index && logo) assert.deepEqual(hashes, JSON.parse(readFileSync(new URL('documents.json', frozen))));
      }
    }
  } finally { rmSync(tmp,{recursive:true,force:true}); }
});
