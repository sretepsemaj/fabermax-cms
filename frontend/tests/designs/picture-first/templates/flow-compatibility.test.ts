import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderMediaIndex, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './fixture.ts';

// SHA-256 of complete base documents, captured before the motion implementation and
// re-captured for DES-HDR-1 (stylesheet only: logo sizes and smaller page titles).
const golden = ['5b293763a1f2152aa497ba89a1362a6e703095dcb8e8a61b47d3d723a2511d42','9784e9711a6cf6c5cd3941f3c52cbf65ee77221c8d19716a8ff1590d1830e6e2','0c857669c957634d16f4d1881c4728e2c5d0941b73e515b3bcc6fcf78f815a0e','03557c19b95559a54d3d6191e1da9d68e69950ae21e6ccfa6271f3058f305cd3','ce244fbdd50e84db8d67289ef448eb02de65ebab38e921d724431ba17d131671'];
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
