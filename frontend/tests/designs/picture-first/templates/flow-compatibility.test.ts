import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderMediaIndex, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './fixture.ts';

// SHA-256 of complete base documents, captured before the motion implementation.
const golden = ['07b8f845a0ee92ea2805ada42cf17e802c60b07289abf22698d9ef0b75e8a1f3','480bd0f4df0c6cca14f22a263846a36008154daee6138560c2cf45a97d09de93','b974c9aa5e8cbbb6a227f0fac5d71860ed9ec4216a85471056b0308c825cb1db','7099d69f25e0b6eb49f1f2f7fad10bd488519295f03d7b7452a458b296c98df2','56b84852f975d0b1711071d5ef47720220a14f4585018da4b638aee9ec99e9c1'];
test('DES-TPL-1: complete unchanged renderer bytes including styles and scripts', async () => {
  const documents = [
    await renderMediaIndex(site, library, { title: 'Studies', categories: library.images.slice(0,3).map(i => ({ name:i.title, path:'/work/'+i.id, image:i.id })) }, imageUrl),
    ...await Promise.all([3,4].map(count => renderContentStory(site, library, { title:'Story', sections:library.images.slice(0,count).map((i,n) => ({ number:n+1, heading:i.title, body:i.alt, image:i.id })) }, imageUrl, d => d.original))),
    await renderContentContact(site, library, { title:'Contact', image:library.images[0].id, details:[{label:'Email',text:'artist@example.test'}], emailLink:'mailto:artist@example.test' }, imageUrl),
    await renderMediaPiece(site, library, {image:library.images[1].id,backLabel:'Studies',backPath:'/work'}, imageUrl, i => '/work/'+i.id, () => '/contact'),
  ];
  const hashes = documents.map(html => createHash('sha256').update(html).digest('hex'));
  assert.deepEqual(hashes, golden);
});
