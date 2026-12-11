import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderHome } from '../../../../src/designs/picture-first/templates/home/index.ts';
import { renderMediaIndex, renderMediaCategory, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl, content } from './fixture.ts';
import { resolveScreenMedia } from '../../../../src/designs/picture-first/screens/resolve-screen-media.ts';

// fab-fmcms-17: this exact additive stylesheet is the only public-renderer
// exception. Remove it before comparing the UNCHANGED pre-edit full-document
// fingerprints below, preserving provenance rather than blessing candidate HTML.
const contactAddition = resolveScreenMedia(`.c-text-sections:has([data-kind="contact"]) { max-width: none; }
.c-text-sections:has([data-kind="contact"]) > .c-text-section { max-width: 40rem; margin-inline: auto; }
.c-text-sections > .c-text-section[data-kind="contact"] { max-width: 76rem; display: grid; gap: 2rem; align-items: center; }
.c-contact-photo { margin: 0; opacity: 1; transform: none; }
.c-contact-photo img { display: block; width: auto; height: auto; max-width: 100%; max-height: 70svh; margin-inline: auto; object-fit: contain; opacity: 1; }
.c-contact-details { min-width: 0; max-width: 40rem; }
.c-contact-details .c-text-body { margin-block: .75rem; }
.c-contact-details a { display: flex; align-items: center; min-height: 44px; text-decoration: underline; text-underline-offset: .2em; }
@media (--sideways) {
  .c-text-section[data-kind="contact"]:has(.c-contact-photo):has(.c-contact-details) { grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); }
}
`);

// Complete documents re-captured only after reviewing the authorized stylesheet diff:
// shared short header (DES-SID-1/HDR-1), content track/opacity and typography (CNT-1/2),
// and grid-spaced paragraphs with the row-headed hidden title (CNT-2/SUB-1).
// Renderer structure and scripts remain guarded independently below. Story/contact
// markup exceptions (SUB-1/CNT-2) have exact semantic tests in content-reading.test.ts.
const golden = ['d6f3e4c91a4bd27a0c2fce841a77ca255f085142863959347e72474677afc111','25d2588f33e1a9bd5feebd5fe398f37217ad398d0fc6dfc7956a730802b26447','2b37ef0732c0f73e67052a5ac7226dca6dda50964426760e3e8717784d1ab143','ce7412eefbb5d07f6ad211e7a7d58570cf6cab28e45ea32ea2d793d20b9877ff','de1ee044fc91bcd54bf8d1d2fc9dd2e042483a39a3ec5cf7ab528700f8b91b13'];
test('DES-TPL-1: complete documents with reviewed content and shared stylesheet exceptions', async () => {
  const documents = [
    await renderMediaIndex(site, library, { title: 'Studies', categories: library.images.slice(0,3).map(i => ({ name:i.title, path:'/work/'+i.id, image:i.id })) }, imageUrl),
    ...await Promise.all([3,4].map(count => renderContentStory(site, library, { title:'Story', sections:library.images.slice(0,count).map((i,n) => ({ number:n+1, heading:i.title, body:i.alt, image:i.id })) }, imageUrl, d => d.original))),
    await renderContentContact(site, library, { title:'Contact', image:library.images[0].id, details:[{label:'Email',text:'artist@example.test'}], emailLink:'mailto:artist@example.test' }, imageUrl),
    await renderMediaPiece(site, library, {image:library.images[1].id,backLabel:'Studies',backPath:'/work'}, imageUrl, i => '/work/'+i.id, () => '/contact'),
  ];
  for (const html of documents.slice(1, 4)) assert.ok(html.includes(contactAddition));
  const hashes = documents.map(html => createHash('sha256').update(html.replace(contactAddition, '')).digest('hex'));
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
