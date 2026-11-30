import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderHome } from '../../../../src/designs/picture-first/templates/home/index.ts';
import { renderMediaIndex, renderMediaCategory, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl, content } from './fixture.ts';

// Complete documents re-captured only after reviewing the authorized stylesheet diff:
// shared short header (DES-SID-1/HDR-1), content track/opacity and typography (CNT-1/2).
// Renderer structure and scripts remain guarded independently below. Story/contact
// markup exceptions (SUB-1/CNT-2) have exact semantic tests in content-reading.test.ts.
const golden = ['146ba7dfc7a46eaa86e847bd619555311ef71da1d372b8c91daaadfc8507016e','dd288d2c8d453d14cda3b4c1088e96bf35a3e4e4a1e42f5d30972a4f1647861d','8a7191a3fdb9d55884f79413e3690b88a8505d31d0b71ab8d4cf8364356b2be7','8f10ec87ad36af5df69fb66bcca632120aa181d6f6a100447a3ccd0e81c9021d','2451cc8dd678a1e7006f4935bfe4cde161157f41166bae6a80294d57d5335eb6'];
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
