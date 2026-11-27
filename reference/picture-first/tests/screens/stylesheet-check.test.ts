import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, symlink, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkStylesheet, checkStylesheets } from '../../src/screens/stylesheet-check.ts';

const Q = 'SCR-DEF-2', H = 'SCR-DEF-3';
function sample(css: string, expected: [number, string][]) {
  const result = checkStylesheet(css, 'sample.css');
  assert.deepEqual(result.map(({ file, line, clause }) => ({ file, line, clause })),
    expected.map(([line, clause]) => ({ file: 'sample.css', line, clause })));
  for (const issue of result) assert.ok(issue.message.trim());
}
test('SCR-DEF-2 media features, lists, imports, custom media and nesting', () => {
  for (const name of ['width', 'aspect-ratio', 'device-width', 'device-aspect-ratio']) {
    for (const prefix of ['', 'min-', 'max-']) {
      for (const condition of [`${prefix}${name}: 2px`, `${prefix}${name}`, `2px <= ${prefix}${name}`, `${prefix}${name} > 2px`]) {
        sample(`@media (${condition}), (width: 1px) {}`, [[1, Q]]);
      }
    }
  }
  sample('@custom-media --local (width:1px);\n@import url("a.css") supports(height:100vh) (width > 2px);', [[1,Q],[2,Q]]);
  sample('@layer a {\n @supports (height:100vh) {\n @MeDiA (MIN-WIDTH/**/:1px) {a {HEIGHT:1VH}}}}', [[3,Q],[3,H]]);
});
test('SCR-DEF-3 physical heights, dimensions and source lines', () => {
  for (const property of ['height', 'MIN-HEIGHT', 'max-height']) {
    for (const value of ['100vh', '.5DVH', '1.2lvh', 'calc(100vh - 2px)', 'min(2vh, 3dvh)', 'max(1px, 2vh)', 'clamp(1px, 2vh, 3px)', 'var(--x, 2vh)']) sample(`a {${property}:${value}}`, [[1,H]]);
  }
  sample('/* a\r\n b */\r\n@media\r\n(width:1px) {\r\na {\r\nheight:\r\n100vh; min-height:2dvh;}}', [[3,Q],[6,H],[7,H]]);
});
test('SCR-DEF-2, SCR-DEF-3 lexical false-positive boundaries', () => {
  sample(`/* @media(width:1px){height:1vh} */
@media (--min-width), (--laptop) {a {height:100svh; width:2vh}}
@media (orientation:landscape) and (prefers-reduced-motion:reduce) {}
@import "width.css" supports(height:100vh) (--tablet);
@supports (height:100vh) {a {height:auto; min-height:0; max-height:20%}}
a[height="100vh"]:height(100vh) { content:"\\\";height:1vh"; background:url(data:height:100vh); --height:100vh; --x:{height:100vh}; height:var(--x); min-height:20px; max-height:100svh }
a {height:"100vh"; height:url(height:100vh); height:var(--100vh); line-height:2vh}
`, []);
});
test('SCR-DEF-3 non-ASCII custom-property identifiers do not expose dimensions', () => {
  sample('a { height: var(--é100vh); }', []);
  sample('a { height: var(--é100vh, 2vh); }', [[1,H]]);
  sample('a { height: var(--屏100dvh); min-height: var(--🌍100lvh); }', []);
});
test('real template and skin stylesheets (SCR-DEF-2, SCR-DEF-3)', async () => {
  const issues = await checkStylesheets(fileURLToPath(new URL('../../', import.meta.url)));
  assert.deepEqual(issues, [], JSON.stringify(issues, null, 2));
});
test('SCR-DEF-2, SCR-DEF-3 recursive roots, ignored paths, symlinks and failures', async () => {
  const root = await mkdtemp(join(tmpdir(), 'stylesheet-check-'));
  try {
    await assert.rejects(checkStylesheets(root));
    for (const dir of ['templates/nested', 'skins/nested', 'other']) await mkdir(join(root, 'src', dir), { recursive:true });
    assert.deepEqual(await checkStylesheets(root), []);
    for (const path of ['src/templates/nested/a.css', 'src/skins/nested/b.css', 'src/other/c.css', 'outside.css', 'src/templates/no.txt']) await writeFile(join(root,path), 'a {height:1vh}');
    await symlink(join(root,'outside.css'), join(root,'src/templates/link.css'));
    await symlink(join(root,'src/other'), join(root,'src/skins/link'));
    const issues = await checkStylesheets(root);
    assert.deepEqual(issues.map(({file,line,clause}) => ({file,line,clause})), ['src/skins/nested/b.css','src/templates/nested/a.css'].map(path => ({file:join(root,path),line:1,clause:H})));
    assert.deepEqual(await checkStylesheets(root), issues);
  } finally { await rm(root, {recursive:true, force:true}); }
});
