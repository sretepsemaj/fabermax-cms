import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderMediaIndex, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './fixture.ts';

// SHA-256 of complete base documents, captured before the motion implementation and
// re-captured for DES-HDR-1 (logo, smaller page titles, always light, working phone Menu).
const golden = ['635130f28782ddc445680b19dd5ec3ad3cbf321038679c058c23a558416f3178','c2f9569e5ba7b6d5c91836d0f7125eb845c366d22b94d36ea03ebb048ff66bc9','bf8dc5f2620b8c43b13d3a1a40c504ad66961a0e2b5734e9553e535d9d921ac7','73b88d75acd5e945b0e871d26dfc021bbf9f9e415ef655da54ad96cd016cd86d','eb3d4b11b4439493955177c258d0a41321ae207136af758d15fd4a45025d7582'];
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
