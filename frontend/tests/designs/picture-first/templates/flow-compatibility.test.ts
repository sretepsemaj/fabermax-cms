import { test } from 'node:test';
import { legacyDefaultHome } from '../legacy-home.ts';
import { baseHome, baseMedia, assertDocument } from '../navigation-base.ts';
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
const golden = ['d6f3e4c91a4bd27a0c2fce841a77ca255f085142863959347e72474677afc111','25d2588f33e1a9bd5feebd5fe398f37217ad398d0fc6dfc7956a730802b26447','2b37ef0732c0f73e67052a5ac7226dca6dda50964426760e3e8717784d1ab143','ce7412eefbb5d07f6ad211e7a7d58570cf6cab28e45ea32ea2d793d20b9877ff','8c26b5e8144f3ab7af528af8a697c56b6ce649b41d62008686cf4fba17ecad0e'];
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
  assertDocument(documents[4], await baseMedia.renderMediaPiece(site, library, { image: library.images[1].id, backLabel: 'Studies', backPath: '/work' }, imageUrl, (i: { id: string }) => '/work/' + i.id, () => '/contact'));
});

// Replace the historical style-stripped check with complete documents. Home/index
// values come from preserved base sources; category/picture permit only DES-PCE-2.
const completeGolden = [
  '2fe117593cba60ae4a82d948b43b0e1b15556c8d594d3c8c3878e89762182e41',
  'd6f3e4c91a4bd27a0c2fce841a77ca255f085142863959347e72474677afc111',
  '558e5263b2f550ad8311957454208b32bc5c68a5e41f23f6c615d627919823a8',
  '8c26b5e8144f3ab7af528af8a697c56b6ce649b41d62008686cf4fba17ecad0e',
];
test('DES-TPL-1: Home, index, category and picture preserve pre-edit markup, content and scripts', async () => {
  const documents = [
    await renderHome(site, library, content(), imageUrl),
    await renderMediaIndex(site, library, { title: 'Studies', categories: library.images.slice(0,3).map(i => ({ name:i.title, path:'/work/'+i.id, image:i.id })) }, imageUrl),
    await renderMediaCategory(site, library, { title: 'Studies', category: 'studies' }, imageUrl, () => '/contact'),
    await renderMediaPiece(site, library, { image:library.images[1].id, backLabel:'Studies', backPath:'/work' }, imageUrl, i => '/work/'+i.id, () => '/contact'),
  ];
  assert.equal(documents[0], await baseHome.renderHome(site, library, content(), imageUrl));
  assert.equal(documents[1], await baseMedia.renderMediaIndex(site, library, { title: 'Studies', categories: library.images.slice(0, 3).map(i => ({ name: i.title, path: '/work/' + i.id, image: i.id })) }, imageUrl));
  assertDocument(documents[2], await baseMedia.renderMediaCategory(site, library, { title: 'Studies', category: 'studies' }, imageUrl, () => '/contact'));
  assertDocument(documents[3], await baseMedia.renderMediaPiece(site, library, { image: library.images[1].id, backLabel: 'Studies', backPath: '/work' }, imageUrl, (i: { id: string }) => '/work/' + i.id, () => '/contact'));
  assert.deepEqual(documents.map((html, i) => createHash('sha256').update(i === 0 ? legacyDefaultHome(html) : html).digest('hex')), completeGolden);
});
