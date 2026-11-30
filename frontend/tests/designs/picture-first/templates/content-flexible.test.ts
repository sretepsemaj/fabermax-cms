import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderContentStory, renderContentContact, type TextSection } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './fixture.ts';

const picture = { number: 1, heading: 'Portrait', body: 'Original body', image: library.images[0].id };
const sections: TextSection[] = [
  { kind: 'text', heading: 'Words', body: ' First <part> \n\n Second & part\n\n' },
  { kind: 'links', title: 'Reading', links: [{ label: '<PDF>', path: '/media/file.pdf' }, { label: 'Email', address: 'mailto:a@example.test' }] },
  { kind: 'questions', questions: [{ question: 'Why?', answer: 'One\n\nTwo' }] },
];

test('DES-TPL-3: zero through four pictures, fifth rejected, exact paragraph parts', async () => {
  for (const count of [0, 1, 2, 3, 4]) {
    const html = await renderContentStory(site, library, { title: 'Story', sections: Array(count).fill(picture), textSections: sections }, imageUrl, d => d.original);
    assert.equal((html.match(/class="g-track c-track"/g) ?? []).length, count);
    assert.ok(html.includes('<p> First &lt;part&gt; </p>\n\n<p> Second &amp; part</p>\n\n<p></p>'));
    assert.ok(html.includes('<dd class="c-answer"><p>One</p>\n\n<p>Two</p></dd>'));
    if (count) assert.ok(html.includes('<div class="c-body">Original body</div>'));
  }
  await assert.rejects(() => renderContentStory(site, library, { title: 'Story', sections: Array(5).fill(picture) }, imageUrl, d => d.original), /zero to four/);
  const html = await renderContentStory(site, library, { title: 'Story', sections: [{ ...picture, body: ' A \n\n B ' }] }, imageUrl, d => d.original);
  assert.ok(html.includes('<div class="c-body"><p> A </p>\n\n<p> B </p></div>'));
});

test('DES-TPL-3: contact trailing text kinds, ordering, links and nested validation', async () => {
  const content = { title: 'Contact', image: picture.image, details: [{ label: 'Email', text: 'Unchanged\n\nstatic' }], emailLink: 'mailto:a@example.test' };
  const render = (textSections?: TextSection[]) => renderContentContact(site, library, { ...content, textSections }, imageUrl);
  const before = await render();
  assert.ok(!before.includes('class="c-text-sections"'));
  const html = await render(sections);
  assert.ok(html.includes('<dd>Unchanged\n\nstatic</dd>'));
  assert.ok(html.indexOf('c-details') < html.indexOf('data-kind="text"'));
  assert.ok(html.indexOf('data-kind="text"') < html.indexOf('data-kind="links"'));
  assert.ok(html.indexOf('data-kind="links"') < html.indexOf('data-kind="questions"'));
  assert.ok(html.includes('href="/media/file.pdf">&lt;PDF&gt;</a>'));
  assert.ok(html.includes('<p> First &lt;part&gt; </p>\n\n<p> Second &amp; part</p>\n\n<p></p>'));
  await assert.rejects(() => render([{ kind: 'text', body: '' }]), /body/);
  await assert.rejects(() => render([{ kind: 'links', title: 'Bad', links: [{ label: 'Unsafe', address: 'javascript:bad()' }] }]), /address/);
});
