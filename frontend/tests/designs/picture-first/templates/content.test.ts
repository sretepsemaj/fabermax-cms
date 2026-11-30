import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './fixture.ts';

const lib = { ...library, documents: [{ id: 'doc', title: 'Paper', original: 'paper.pdf' }] };
// Deliberately mutable runtime input for malformed-content checks.
const story: any = { title: 'Story', sections: library.images.slice(0, 3).map((image, i) => ({ number: i + 1, heading: image.title, body: 'First <script>bad()</script>\n\nSecond & paragraph', image: image.id })), textSections: [{ kind: 'text', body: 'One\n\nTwo' }, { kind: 'questions', questions: [{ question: 'Why?', answer: 'One\n\nTwo' }] }, { kind: 'links', title: 'Links', links: [{ label: 'Site', path: '/pastels/' }, { label: 'Web', address: 'https://example.test/' }, { label: 'Email', address: 'mailto:a@example.test' }, { label: 'Phone', address: 'tel:+123' }, { label: 'PDF', document: 'doc' }] }] };

test('DES-TPL-1: story escaping, document lookup, three/four pictures and nested validation', async () => {
  const saved = structuredClone(story), calls: string[] = [];
  const documentUrl = (document: { id: string; original: string }) => { calls.push(document.id); return '/documents/' + document.original; };
  const render = (content = story, library = lib) => renderContentStory(site, library, content, imageUrl, documentUrl);
  const html = await render();
  assert.deepEqual(story, saved); assert.deepEqual(calls, ['doc']);
  assert.match(html, /&lt;script&gt;/); assert.match(html, /<p>One<\/p>\n\n<p>Two<\/p>/); assert.match(html, /href="\/documents\/paper.pdf"/);
  assert.equal((html.match(/class="g-track c-track"/g) || []).length, 3);
  await render({ ...story, sections: [...story.sections, story.sections[0]] });
  for (const change of [x => x.sections = Array(5).fill(x.sections[0]), x => x.sections[0].number = Infinity, x => x.sections[0].eyebrow = ' ', x => x.sections[0].body = '', x => x.sections[0].image = 'missing', x => x.textSections = [{ kind: 'wrong' }], x => x.textSections = [{ kind: 'questions', questions: [{ question: '?', answer: 3 }] }], x => x.sections[0].link = { label: 'Bad', path: '/ok', address: 'https://example.test' }, x => x.sections[0].link = { label: 'Bad', document: 'missing' }] as ((value: any) => void)[]) {
    const bad = structuredClone(story); change(bad); await assert.rejects(() => render(bad));
  }
  for (const address of ['javascript:bad()', 'data:text/plain,no', 'file:///x', '//example.test', 'https:\\evil', 'java\nscript:bad()']) {
    const bad = structuredClone(story); bad.sections[0].link = { label: 'No', address }; await assert.rejects(() => render(bad));
  }
  for (const key of ['width', 'height', 'alt']) {
    const bad: any = structuredClone(lib); bad.images[0][key] = key === 'alt' ? '' : 0; await assert.rejects(() => render(story, bad));
  }
  await assert.rejects(() => renderContentStory(site, lib, story, () => '', documentUrl));
  await assert.rejects(() => renderContentStory(site, lib, story, imageUrl, () => ''));
  await assert.rejects(() => renderContentStory(site, lib, story, imageUrl, () => { throw Error('sentinel'); }), /sentinel/);
});

test('DES-TPL-1: contact validates nested fields and preserves escaped static details', async () => {
  const content = { title: 'Contact', image: library.images[0].id, details: [{ label: '<Email>', text: 'One\n\nTwo & three' }], emailLink: 'mailto:a@example.test?subject=Hello%20there' };
  const saved = structuredClone(content);
  const render = (value: any, callback = imageUrl) => renderContentContact(site, library, value, callback);
  const html = await render(content);
  assert.match(html, /&lt;Email&gt;/); assert.match(html, /One\n\nTwo &amp; three/); assert.deepEqual(content, saved);
  await render({ ...content, intro: undefined, details: [] });
  for (const emailLink of ['mailto:', 'mailto:?subject=x', 'x@example.test', 'https://example.test', 'mailto:a\\b']) await assert.rejects(() => render({ ...content, emailLink }), /emailLink/);
  for (const details of [[null], [[]], [{ label: '', text: 'x' }], [{ label: 'x', text: null }]]) await assert.rejects(() => render({ ...content, details }), /details/);
  await assert.rejects(() => render(content, () => ''), /image URL/);
  await assert.rejects(() => render(content, () => { throw Error('callback sentinel'); }), /callback sentinel/);
});
