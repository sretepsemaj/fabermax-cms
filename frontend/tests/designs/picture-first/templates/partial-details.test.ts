import { test } from 'node:test';
import type { Piece } from '../../../../src/designs/picture-first/library.ts';
import assert from 'node:assert/strict';
import { renderMediaCategory } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { pictureFirst } from '../../../../src/designs/picture-first/skin/index.ts';
import { site, library, imageUrl } from './fixture.ts';

const escape = (value: string) => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
test('DES-TPL-2: every category piece appears with only its nonblank details in order', async () => {
  for (const [piece, expected] of [[{}, []], [{ medium: 'Ink' }, ['Ink']], [{ size: '24" X 20"', price: '$ 4,600 - framed' }, ['24" X 20"', '$ 4,600 - framed']], [{ medium: ' \t ', size: '', price: '\n' }, []], [{ medium: ' Giclee on Paper ', size: ' Small ', price: ' $4 ' }, [' Giclee on Paper ', ' Small ', ' $4 ']]] as [Piece, string[]][]) {
    const image = { ...library.images[0], piece };
    const images = [image, { ...library.images[1], piece: undefined }, { ...library.images[2], category: 'other' }];
    const html = await renderMediaCategory(site, { ...library, images }, { title: 'Pictures', category: image.category }, imageUrl, () => '/contact');
    assert.match(html, new RegExp(`<h2>${image.title}</h2>`));
    assert.ok(!html.includes(`<h2>${library.images[1].title}</h2>`));
    assert.ok(!html.includes(`<h2>${library.images[2].title}</h2>`));
    assert.deepEqual([...html.matchAll(/<p class="g-meta">(.*?)<\/p>/g)].map(m => m[1]), expected.map(escape));
  }
});
test('DES-CMS-1 DES-TPL-1: empty tagline omits elements while nonempty tagline escapes unchanged', () => {
  const blank = { ...site, tagline: '' };
  assert.ok(!pictureFirst.homeHeader(blank).includes('<p'));
  assert.ok(!pictureFirst.sharedFooter(blank).includes('<p'));
  const full = { ...site, tagline: ' Painter & maker ' };
  assert.ok(pictureFirst.homeHeader(full).includes('<p class="g-eyebrow"> Painter &amp; maker </p>'));
  assert.ok(pictureFirst.sharedFooter(full).includes('<p> Painter &amp; maker </p>'));
});
