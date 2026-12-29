import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { auditFrontendImports } from '../support/frontend-import-audit.mjs';

test('DES-ORG-4: every frontend source has a consumer and all local imports resolve', async () => {
  const frontend = fileURLToPath(new URL('../../', import.meta.url));
  const result = await auditFrontendImports(frontend);
  const expected = readdirSync(join(frontend, 'src'), { recursive: true })
    .map(name => `src/${name}`).filter(path => /\.(ts|astro|css)$/.test(path)).sort();
  assert.deepEqual(result.files.filter(path => /\.(ts|astro|css)$/.test(path)), expected);
  assert.deepEqual(result.unresolved, []);
  assert.deepEqual(result.unimported, []);
});

test('DES-ORG-4: only real dependencies reachable from entry points count', async t => {
  const root = mkdtempSync(join(tmpdir(), 'import-audit-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const put = (path, text) => { mkdirSync(dirname(join(root, path)), { recursive: true }); writeFileSync(join(root, path), text); };
  put('src/pages/index.astro', `---\nimport '../styles.css';\nimport type { Row } from '../types';\n---\n<!-- <script>import '../ghost'</script> -->\n<script>import('../menu');</script>`);
  put('src/styles.css', `@import "base.css"; /* @import './unused.css'; */`);
  put('src/base.css', `.live { background: url(icon.svg#one); content: 'url(ghost.ts)'; }`);
  put('src/icon.svg', '<svg/>'); put('src/unused.css', '');
  put('src/types.ts', 'export interface Row {}');
  put('src/menu/index.ts', `export * from './leaf';\n// import '../ghost';\nconst message = "import '../ghost'";`);
  put('src/menu/leaf.ts', `import './missing';`);
  put('src/ghost.ts', `import './Ghost.astro';`);
  put('src/Ghost.astro', `---\nimport './ghost';\n---\n<p>Unreachable cycle</p>`);
  const result = await auditFrontendImports(root);
  assert.deepEqual(result.unimported, ['src/Ghost.astro', 'src/ghost.ts', 'src/unused.css']);
  assert.deepEqual(result.unresolved, ['src/menu/leaf.ts: ./missing']);
  put('src/menu/missing.ts', '');
  put('src/pages/connected.ts', `import '../ghost'; import '../unused.css';`);
  const connected = await auditFrontendImports(root);
  assert.deepEqual(connected.unimported, []); assert.deepEqual(connected.unresolved, []);
});
