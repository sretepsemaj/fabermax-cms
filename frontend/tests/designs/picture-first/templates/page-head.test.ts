import test from 'node:test';
import assert from 'node:assert/strict';
import { renderHome } from '../../../../src/designs/picture-first/templates/home/index.ts';
import { renderMediaIndex, renderMediaCategory, renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import type { PageOptions } from '../../../../src/designs/picture-first/templates/page-head.ts';
import { site, library, content } from './fixture.ts';

const image = () => '/images/picture.png';
const links = [{ label: 'File', path: '/media/file.pdf' }, { label: 'External', address: 'https://example.com' }, { label: 'Mail', address: 'mailto:artist@example.com' }, { label: 'Phone', address: 'tel:+1234' }];
const textSections = [{ kind: 'links' as const, title: 'Links', links }];
const renderers: Record<string, (options?: PageOptions) => Promise<string>> = {
  Home: (...options) => renderHome(site, library, content(), image, ...options),
  MediaIndex: (...options) => renderMediaIndex(site, library, { title: 'Work', categories: [{ name: 'Studies', path: '/work/studies', image: 'study-0' }] }, image, '/work/', ...options),
  MediaCategory: (...options) => renderMediaCategory(site, library, { title: 'Studies', category: 'studies' }, image, () => '/contact', '/work/', ...options),
  MediaPiece: (...options) => renderMediaPiece(site, library, { image: 'study-1', backLabel: 'Work', backPath: '/work/' }, image, value => `/work/studies/${value.id}`, () => '/contact', '/work/', ...options),
  ContentStory: (...options) => renderContentStory(site, library, { title: 'Story', sections: [], textSections }, image, () => '/media/file.pdf', '/work/', ...options),
  ContentContact: (...options) => renderContentContact(site, library, { title: 'Contact', image: 'study-0', details: [], emailLink: 'mailto:artist@example.com', textSections }, image, '/work/', ...options),
};
for (const [name, render] of Object.entries(renderers)) {
  test(`DES-PAG-1: ${name} optional head/href and omitted context equality`, async () => {
    const plain = await render();
    assert.equal(await render(undefined), plain);
    assert.equal(await render({}), plain);
    const calls: string[] = [];
    const value = `A&<>"'`;
    const html = await render({ head: { lang: value, description: value, canonical: value, ogTitle: value, ogDescription: value, ogUrl: value, robots: value }, href: path => { calls.push(path); return '/base' + path; } });
    assert.match(html, /<html lang="A&amp;&lt;&gt;&quot;&#39;">/);
    for (const key of ['description', 'og:title', 'og:description', 'og:url', 'robots', 'twitter:title', 'twitter:description']) assert.ok(html.includes(`="${key}" content="A&amp;&lt;&gt;&quot;&#39;"`));
    assert.ok(html.includes('<link rel="canonical" href="A&amp;&lt;&gt;&quot;&#39;">'));
    assert.ok(html.includes('property="og:type" content="website"'));
    assert.ok(html.includes('name="twitter:card" content="summary"'));
    assert.ok(html.indexOf('name="description"') > html.indexOf('name="viewport"'));
    assert.ok(html.indexOf('name="description"') < html.indexOf('<title>'));
    assert.equal((html.match(/<title>/g) ?? []).length, 1);
    assert.equal((html.match(/name="viewport"/g) ?? []).length, 1);
    assert.ok(calls.length > 0);
    assert.ok(calls.every(path => !path.startsWith('/base')));
    assert.doesNotMatch(html, /href="\/(?!base)/);
    assert.equal((plain.match(/aria-current="page"/g) ?? []).length, (html.match(/aria-current="page"/g) ?? []).length);
    if (plain.includes('href="#menu"')) assert.ok(html.includes('href="#menu"'));
    for (const url of ['https://example.com', 'mailto:artist@example.com', 'tel:+1234']) if (plain.includes(`href="${url}"`)) assert.ok(html.includes(`href="${url}"`));
    if (plain.includes('<img')) assert.ok(html.includes('src="/images/picture.png"'));
  });
}
