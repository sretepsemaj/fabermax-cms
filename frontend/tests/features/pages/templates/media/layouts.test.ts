import { test } from 'node:test';
import assert from 'node:assert/strict';
import { normalizeImageTemplateContent } from '../../../../../src/features/pages/templates/media/schema/content.ts';

test('saved media layout values remain valid in the editor', () => {
  const normalized = (value: unknown) => normalizeImageTemplateContent({ display: { layout_variant: value } }).display.layout_variant;
  for (const choice of ['grid', 'drawer', 'flow']) assert.equal(normalized(choice), choice);
  for (const unknown of ['scenes', 'unknown-gallery', '', null, undefined, {}, 4]) assert.equal(normalized(unknown), 'grid');
});
