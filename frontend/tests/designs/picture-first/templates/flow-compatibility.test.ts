import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderHome } from '../../../../src/designs/picture-first/templates/home/index.ts';
import { renderMediaIndex, renderMediaCategory, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl, content } from './fixture.ts';

// Complete documents re-captured only after reviewing the authorized stylesheet diff:
// shared short header (DES-SID-1/HDR-1), content track/opacity and typography (CNT-1/2),
// and grid-spaced paragraphs with the row-headed hidden title (CNT-2/SUB-1).
// Renderer structure and scripts remain guarded independently below. Story/contact
// markup exceptions (SUB-1/CNT-2) have exact semantic tests in content-reading.test.ts.
const golden = ['146ba7dfc7a46eaa86e847bd619555311ef71da1d372b8c91daaadfc8507016e','27a4bfbc207f08dc06ae5fa33f1d09727a0947de6b5faa82990856d75412f5f2','70653955d441e22ab7c35bbadefae05299cd8d992566bb134447af05c9e63f7a','6201822aeb9d3d80fe26a39fe5d4721911d4fe1146740fb11d9f5acdf46c94a0','2451cc8dd678a1e7006f4935bfe4cde161157f41166bae6a80294d57d5335eb6'];
test('DES-TPL-1: complete documents with reviewed content and shared stylesheet exceptions', async () => {
  const documents = [
    await renderMediaIndex(site, library, { title: 'Studies', categories: library.images.slice(0,3).map(i => ({ name:i.title, path:'/work/'+i.id, image:i.id })) }, imageUrl),
    ...await Promise.all([3,4].map(count => renderContentStory(site, library, { title:'Story', sections:library.images.slice(0,count).map((i,n) => ({ number:n+1, heading:i.title, body:i.alt, image:i.id })) }, imageUrl, d => d.original))),
    await renderContentContact(site, library, { title:'Contact', image:library.images[0].id, details:[{label:'Email',text:'artist@example.test'}], emailLink:'mailto:artist@example.test' }, imageUrl),
    await renderMediaPiece(site, library, {image:library.images[1].id,backLabel:'Studies',backPath:'/work'}, imageUrl, i => '/work/'+i.id, () => '/contact'),
  ];
  const hashes = documents.map(html => createHash('sha256').update(html).digest('hex'));
  assert.deepEqual(hashes, golden);
});

// Captured BEFORE implementation from base 2d479fb's supplied worktree snapshot.
// Provenance: rebuilding its Git tree (excluding only the harness .git pointer and
// our temporary capture script) yielded 32e0060d1ac1db5b61fc919e331b840d422b7b71,
// exactly the base tree in /fas/in/context.json. Its five old full-document goldens
// also passed unchanged. These are NOT candidate-generated expectations.
// No ancestor-current input is used;
// that authorized header/Menu difference is tested separately in content-reading.
const markupGolden = [
  '3b5f48355842282723186fde49deeefe7c5a5e4e81b5cf19a39b2d46c5795bf1',
  '347fb77330b20c89c125be335bc8ab3f08de441cefe74a35ef72eddd4eca155b',
  '7024409d8024e942435aa2181bc639321a9c1aa5f6d6ecba3240da3bfda5bdf8',
  'ea62a0d2e24914ebc2356129de9cbd8c4f1f52898ed29e3be30432dc1f35c168',
];
test('DES-TPL-1: Home, index, category and picture preserve pre-edit markup, content and scripts', async () => {
  const documents = [
    await renderHome(site, library, content(), imageUrl),
    await renderMediaIndex(site, library, { title: 'Studies', categories: library.images.slice(0,3).map(i => ({ name:i.title, path:'/work/'+i.id, image:i.id })) }, imageUrl),
    await renderMediaCategory(site, library, { title: 'Studies', category: 'studies' }, imageUrl, () => '/contact'),
    await renderMediaPiece(site, library, { image:library.images[1].id, backLabel:'Studies', backPath:'/work' }, imageUrl, i => '/work/'+i.id, () => '/contact'),
  ];
  assert.deepEqual(documents.map(html => createHash('sha256').update(html.replace(/<style>[^]*?<\/style>/g, '<style></style>')).digest('hex')), markupGolden);
});
