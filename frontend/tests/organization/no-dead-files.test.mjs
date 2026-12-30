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

function fixture(t) {
  const temp = mkdtempSync(join(tmpdir(), 'import-audit-'));
  const root = join(temp, 'frontend');
  t.after(() => rmSync(temp, { recursive: true, force: true }));
  const put = (path, text) => { mkdirSync(dirname(join(root, path)), { recursive: true }); writeFileSync(join(root, path), text); };
  return { root, put };
}

test('DES-ORG-4: only real dependencies reachable from entry points count', async t => {
  const { root, put } = fixture(t);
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

test('DES-ORG-4: nested stylesheet URLs are local unless they import a package', async t => {
  const { root, put } = fixture(t);
  put('package.json', JSON.stringify({ dependencies: { tailwindcss: '*' } }));
  put('src/pages/index.ts', "import '../styles/main.css';");
  put('src/styles/main.css', '@import "tailwindcss/preflight"; @import "theme/base.css";');
  put('src/styles/theme/base.css', '');
  const present = await auditFrontendImports(root);
  assert.deepEqual(present.unimported, []);
  assert.deepEqual(present.unresolved, []);
  rmSync(join(root, 'src/styles/theme/base.css'));
  assert.deepEqual((await auditFrontendImports(root)).unresolved, ['src/styles/main.css: ./theme/base.css']);
});

test('DES-ORG-4: backend roots follow staged imports and Node invocations, not caller filenames', async t => {
  const { root, put } = fixture(t);
  const service = 'backend/app/services/export';
  const checker = `../${service}/picture_first.py`;
  const invoke = file => `subprocess.run(['node', str(frontend / 'src' / '${file}')], cwd=frontend)`;
  put('src/pages/index.astro', '<p>ordinary route</p>');
  put('src/command.mjs', '');
  put('src/enumerate.ts', '');
  put(checker, invoke('command.mjs'));
  const stage = spec => put(`../${service}/builder.py`, `
FRONTEND_ROOT = check_picture_first = _run_static_build = None

def build_static_astro_export(**kwargs):
    src = FRONTEND_ROOT / 'src'
    (src / 'pages/index.astro').write_text("---\\nimport '${spec}';\\n---\\n")
    _run_static_build(export_src_dir=src)
`);
  stage('../enumerate');
  const present = await auditFrontendImports(root);
  assert.deepEqual(present.unimported, []);
  assert.deepEqual(present.unresolved, []);

  put(checker, `# ${invoke('command.mjs')}\nmention = ${JSON.stringify(invoke('command.mjs'))}`);
  assert.deepEqual((await auditFrontendImports(root)).unimported, ['src/command.mjs']);

  put(checker, invoke('missing.mjs'));
  stage('../missing-routes');
  const changed = await auditFrontendImports(root);
  assert.deepEqual(changed.unimported, ['src/command.mjs', 'src/enumerate.ts']);
  assert.deepEqual(changed.unresolved, [
    `${service}/builder.py (src/pages/index.astro): ../missing-routes`, `${service}/picture_first.py: src/missing.mjs`,
  ]);
});
