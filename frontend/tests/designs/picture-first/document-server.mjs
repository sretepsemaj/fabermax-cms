import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = fileURLToPath(new URL('../../../', import.meta.url));

// The manifest is a historical inventory, not a list of files to restore.
// Supply frozen bytes at the original module ID only when Vite loads that input.
export function frozenSources(frozen, commit) {
  const { baseCommit, files } = JSON.parse(readFileSync(new URL('provenance.json', frozen)));
  assert.equal(baseCommit, commit);
  return {
    name: 'picture-first-document-reference', enforce: 'pre',
    load(id) {
      const name = 'frontend/' + relative(root, id);
      if (!name.startsWith('frontend/src/') || !Object.hasOwn(files, name)) return null;
      const bytes = readFileSync(new URL(`files/${name}.txt`, frozen));
      assert.equal(createHash('sha256').update(bytes).digest('hex'), files[name], name);
      return bytes.toString('utf8');
    },
  };
}

export function documentServer(cacheDir, reference) {
  return createServer({ root, base: '/folio/', envFile: false, configFile: false, cacheDir,
    server: { middlewareMode: true, watch: null, hmr: false, ws: false },
    plugins: reference ? [reference] : [],
  });
}
