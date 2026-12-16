import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { partDocuments } from './parts-documents.mjs';

test('DES-PRT-2: complete Vite site and export documents match the untouched base', {timeout:120000}, async () => {
  const expected = JSON.parse(readFileSync(new URL('../../fixtures/fmcms40-base/documents.json', import.meta.url)));
  assert.deepEqual(await partDocuments(), expected);
});
