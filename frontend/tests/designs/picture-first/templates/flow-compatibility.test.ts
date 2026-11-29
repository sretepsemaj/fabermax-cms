import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderMediaIndex, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './fixture.ts';

// SHA-256 of complete base documents, captured before the motion implementation and
// re-captured for DES-HDR-1 (stylesheet only: logo sizes and smaller page titles).
const golden = ['fe2d0f7cbbedcf2d9b3acb5f27606bbc7c0561508de7a834f3ed325f3b95e13f','eaaf0366c7e460444558a471c1af3db9b1c453814c88bfc47e65b9de80ac9b96','b10e4b588834bda085e0a0692677c4f894279318915222603eee9bd0054833a0','efa78053984d424e35c5fd58da77b21bb902f0d37fa768e6670ebd87f751a9cb','d0dc913403da92c236f0bfda3fc70bb2eac6f72da7ea0fb48514f2d0477e5a27'];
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
