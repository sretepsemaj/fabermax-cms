import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { pictureFirst } from '../../../src/designs/picture-first/skin/index.ts';
import { checkStylesheets } from '../../../src/designs/picture-first/screens/stylesheet-check.ts';

test('DES-PKG-1: embedded styles and runtime imports remain inside designs', async () => {
  const root = fileURLToPath(new URL('../../../src/designs/', import.meta.url));
  const walk = (path: string): string[] => readdirSync(path, { withFileTypes: true }).flatMap(entry => entry.isDirectory() ? walk(resolve(path, entry.name)) : [resolve(path, entry.name)]);
  for (const path of walk(root).filter(path => path.endsWith('.ts'))) {
    const text = readFileSync(path, 'utf8');
    assert.doesNotMatch(text, /node:fs|\breadFile\s*\(|\brequire\s*\(|\bimport\s*\(/);
    for (const match of text.matchAll(/import\s+(.*?)\s+from\s+['"]([^'"]+)['"]/g)) {
      if (match[1].startsWith('type ')) continue;
      assert.ok(resolve(dirname(path), match[2]).startsWith(root));
      // The shared capability JSON is a portable module import, not runtime I/O.
      assert.ok(match[2].endsWith('.ts') || (['draws', 'fonts'].some(name => path.endsWith(`/picture-first/${name}.ts`) && match[2] === `./${name}.json`)));
      if (match[2].endsWith('.json')) assert.match(text, /with \{ type: 'json' \}/);
    }
  }
  for (const [name, css] of Object.entries(pictureFirst.styles)) {
    assert.equal(typeof css, 'string'); assert.ok(css.length > 0);
    assert.equal((await import(`../../../src/designs/picture-first/skin/${name}.css.ts`)).default, css);
  }
  assert.deepEqual(await checkStylesheets(), []);
});
