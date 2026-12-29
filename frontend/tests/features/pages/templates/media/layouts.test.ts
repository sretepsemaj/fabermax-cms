import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as layouts from '../../../../../src/features/pages/templates/media/layouts.ts';

test('saved media layout values remain valid in the editor', () => {
  const choices = ['grid', 'drawer', 'flow'];
  assert.deepEqual([...layouts.IMAGE_GALLERY_LAYOUT_VALUES], choices);
  assert.deepEqual(layouts.IMAGE_GALLERY_LAYOUT_OPTIONS.map(option => option.value), choices);
  for (const choice of choices) {
    assert.equal(layouts.isImageGalleryLayout(choice), true);
    assert.equal(layouts.resolveImageGalleryLayout(choice), choice);
  }
  for (const unknown of ['scenes', 'unknown-gallery', '', null, undefined, {}, 4]) {
    assert.equal(layouts.isImageGalleryLayout(unknown), false);
    assert.equal(layouts.resolveImageGalleryLayout(unknown), 'grid');
  }
});
