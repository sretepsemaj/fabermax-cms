import { test } from 'node:test';
import assert from 'node:assert/strict';
import ts from 'typescript';
import { readdirSync, readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { pictureFirst } from '../../src/site/style/index.ts';
import { checkStylesheets } from '../../src/site/screens/stylesheet-check.ts';

const root = fileURLToPath(new URL('../../src/site/', import.meta.url));
const walk = (path: string): string[] => readdirSync(path, { withFileTypes: true }).flatMap(entry => entry.isDirectory() ? walk(resolve(path, entry.name)) : [resolve(path, entry.name)]);

test('DES-ORG-2: route, readers and renderers live in named site folders', () => {
  const entries = readdirSync(root, { withFileTypes: true });
  assert.deepEqual(entries.filter(e => e.isDirectory()).map(e => e.name).sort(),
    ['motion', 'page-kinds', 'parts', 'read', 'screens', 'style']);
  assert.ok(entries.some(e => e.name === 'route.ts' && e.isFile()));
  const readers = readdirSync(resolve(root, 'read'));
  for (const name of ['cms', 'sections', 'gallery', 'home-photos', 'page-photos', 'library']) {
    assert.ok(readers.includes(`${name}.ts`), name);
  }
});

test('DES-ORG-2: site modules are implementations, not forwarding files', () => {
  for (const path of walk(root).filter(path => path.endsWith('.ts'))) {
    const file = ts.createSourceFile(path, readFileSync(path, 'utf8'), ts.ScriptTarget.Latest);
    assert.ok(file.statements.some(s => !ts.isImportDeclaration(s) && !ts.isExportDeclaration(s) && !ts.isEmptyStatement(s)), path);
  }
});

test('DES-ORG-1: site imports and re-exports outside the drawing are type-only', () => {
  for (const path of walk(root).filter(path => /\.(?:[cm]?js|tsx?)$/.test(path))) {
    const tree = ts.createSourceFile(path, readFileSync(path, 'utf8'), ts.ScriptTarget.Latest);
    for (const s of tree.statements) {
      if (!(ts.isImportDeclaration(s) || ts.isExportDeclaration(s)) || !s.moduleSpecifier) continue;
      const spec = s.moduleSpecifier;
      assert.ok(ts.isStringLiteral(spec));
      if (spec.text.startsWith('.') && resolve(dirname(path), spec.text).startsWith(root)) continue;
      assert.ok(ts.isImportDeclaration(s) ? s.importClause?.isTypeOnly : s.isTypeOnly, `${path}: ${spec.text}`);
    }
  }
});

test('DES-PKG-1: embedded styles and runtime imports remain inside site/', async () => {
  for (const path of walk(root).filter(path => path.endsWith('.ts'))) {
    const text = readFileSync(path, 'utf8');
    assert.doesNotMatch(text, /node:fs|\breadFile\s*\(|\brequire\s*\(|\bimport\s*\(/);
    for (const match of text.matchAll(/import\s+(.*?)\s+from\s+['"]([^'"]+)['"]/g)) {
      if (match[1].startsWith('type ')) continue;
      assert.ok(resolve(dirname(path), match[2]).startsWith(root));
      // The shared capability JSON is a portable module import, not runtime I/O.
      assert.ok(match[2].endsWith('.ts') || (['draws', 'fonts'].some(name => path.endsWith(`/site/${name}.ts`) && match[2] === `./${name}.json`)));
      if (match[2].endsWith('.json')) assert.match(text, /with \{ type: 'json' \}/);
    }
  }
  for (const [name, css] of Object.entries(pictureFirst.styles)) {
    assert.equal(typeof css, 'string'); assert.ok(css.length > 0);
    assert.equal((await import(`../../src/site/style/${name}.css.ts`)).default, css);
  }
  assert.deepEqual(await checkStylesheets(), []);
});
