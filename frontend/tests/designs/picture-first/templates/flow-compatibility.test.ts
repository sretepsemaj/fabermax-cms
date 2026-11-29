import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderMediaIndex, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './fixture.ts';

// SHA-256 of complete base documents, captured before the motion implementation and
// re-captured for DES-HDR-1 (logo, smaller page titles, always light, working phone Menu).
const golden = ['a4a436fe84a51f47f0d9bfcaafe7be00765d501a24d91e824275195980f5f61e','87e346a19269bb5b866b8e144e2930a53e9a5eb45b840d09b4b1ba1731f75505','f48826e83252f423950c9a4696588e00699e4e037662daa460bafae60f29a6bf','81b9058a90f26b14a17c6703117758f812e18e85ca9fcdc613424164778b9359','755730b5679b941840d6c2799fa6c26f3d1898c98aaa131a7b642a046c5eec87'];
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
