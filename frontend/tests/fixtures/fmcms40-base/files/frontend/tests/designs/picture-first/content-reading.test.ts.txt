import test from 'node:test';
import assert from 'node:assert/strict';
import { readingFixture } from './content-reading-fixture.ts';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { pictureFirst } from '../../../src/designs/picture-first/skin/index.ts';
import { bodyHtml, renderTextSections, renderContentNavigation } from '../../../src/designs/picture-first/templates/content/text.ts';
import { renderContentStory } from '../../../src/designs/picture-first/templates/content/story.ts';
import { site, library, imageUrl } from './templates/fixture.ts';

const render = async (data: any, path: string) => {
  const result = await renderSitePage({ ...data, path });
  assert.equal(result.kind, 'page');
  if (result.kind !== 'page') throw Error('Not rendered');
  return result.html;
};
const row = (html: string) => html.match(/<nav class="c-navigation"[^>]*>(.*?)<\/nav>/)?.[1];

test('DES-SUB-1: split parent/child order, current header and Menu, no Contact row and unchanged top-level nav', async () => {
  const { data, original, about, contact } = readingFixture();
  const before = structuredClone(data);
  assert.deepEqual(fromCms(data.site, data.pages, data.media).site.nav, fromCms(original.site, original.pages, original.media).site.nav);
  for (const path of ['/about', '/about/selected-press']) {
    const html = await render(data, path);
    assert.equal(row(html), `<a href="/about"${path === '/about' ? ' aria-current="page"' : ''}>About</a><a href="/about/selected-press"${path.endsWith('selected-press') ? ' aria-current="page"' : ''}>Selected press</a>`);
    // The row heads the page; the title stays for screen readers only, so the name is not shown twice.
    assert.match(html, /<h1 class="s-hidden">[^<]+<\/h1><nav class="c-navigation"/);
    const header = html.match(/<header[^>]*>.*?<\/header>/)![0];
    assert.equal((header.match(/aria-current="page" href="\/about"/g) ?? []).length, 2);
    assert.doesNotMatch(header, /href="\/about\/selected-press"/);
  }
  assert.equal(row(await render(data, '/contact')), undefined);
  assert.equal(row(await render(original, '/about')), undefined);
  for (const html of [await render(data, '/contact'), await render(original, '/about')]) assert.match(html, /<section class="s-title"><h1>[^<]+<\/h1>/);
  assert.deepEqual(data, before);
  assert.equal(contact.content.sections[1].id, 'imp_about_more_3');
  assert.ok(!about.content.sections.some((s: any) => ['imp_about_more_3', 'org_about_11'].includes(s.id)));
});

test('DES-SUB-1: published menu filtering and stable order, published parent required', async () => {
  const { data, about } = readingFixture();
  const child = data.pages.find((p: any) => p.id === 102);
  for (const [id, order, visible, published] of [[105, 1, true, true], [104, 1, true, true], [106, null, true, true], [107, 0, false, true], [108, 0, true, false]])
    data.pages.push({ ...structuredClone(child), id, nav_order: order, show_in_nav: visible, published, title: String(id), nav_label: String(id), path: '/about/' + id });
  const html = row(await render(data, '/about'))!;
  assert.deepEqual([...html.matchAll(/href="([^"]+)"/g)].map(m => m[1]), ['/about', '/about/selected-press', '/about/104', '/about/105', '/about/106']);
  about.published = false;
  assert.equal(row(await render(data, child.path)), undefined);
});

test('DES-SUB-1: ancestor boundaries match identically in header and Menu', () => {
  const nav = [{ label: 'About', path: '/about' }, { label: 'Pastels', path: '/pastels' }];
  for (const [path, current] of [['/about/selected-press', '/about'], ['/pastels/landscapes', '/pastels'], ['/aboutness', undefined], ['/pastels-extra', undefined]]) {
    const html = pictureFirst.sharedHeader({ ...site, nav }, path);
    assert.equal((html.match(/aria-current="page"/g) ?? []).length, current ? 2 : 0);
    if (current) assert.equal((html.match(new RegExp(`aria-current="page" href="${current}"`, 'g')) ?? []).length, 2);
  }
});

test('DES-SUB-1: optional navigation validates and escapes labels/paths through href context', async () => {
  const content = { title: 'Words', sections: [], navigation: [{ label: '<About & "us">', path: '/about', current: true }] };
  const html = await renderContentStory(site, library, content, imageUrl, d => d.original, undefined, { href: p => '/prefix' + p + '?x="&y=1' });
  assert.equal(row(html), '<a href="/prefix/about?x=&quot;&amp;y=1" aria-current="page">&lt;About &amp; &quot;us&quot;&gt;</a>');
  assert.equal(renderContentNavigation([{ label: '<A>', path: '/a?x="&y=1', current: false }]), '<nav class="c-navigation" aria-label="Related pages"><a href="/a?x=&quot;&amp;y=1">&lt;A&gt;</a></nav>');
  assert.equal(renderContentNavigation(undefined), '');
  assert.throws(() => renderContentNavigation([{ label: 'A', path: '/', current: 'yes' } as any]), /current/);
  assert.throws(() => renderContentNavigation([{ label: '', path: '/', current: false }]), /label/);
});

test('DES-CNT-2: exact escaped prose, blank-line paragraphs and shared year/rest elements', () => {
  const prose = '2011  First <show> & "work"\n\n2012 – 2023\tSecond\'s show\r\n \r\nAfterword ';
  assert.equal(bodyHtml(prose), '<p class="c-year-row"><span class="c-year">2011</span><span class="c-year-rest">  First &lt;show&gt; &amp; &quot;work&quot;</span></p>\n\n<p class="c-year-row"><span class="c-year">2012 – 2023</span><span class="c-year-rest">\tSecond&#39;s show</span></p>\r\n \r\n<p>Afterword </p>');
  assert.match(bodyHtml('2012 - 2023 A'), /c-year">2012 - 2023<\/span><span class="c-year-rest"> A/);
  assert.equal(bodyHtml(' Single <paragraph> '), ' Single &lt;paragraph&gt; ');
  const html = renderTextSections([{ kind: 'text', heading: 'ABOUT', body: prose }, { kind: 'questions', questions: [{ question: 'Solo exhibitions', answer: 'One\n\nTwo' }] }, { kind: 'text', heading: 'Other', body: 'Kept' }], () => '', 'About');
  assert.doesNotMatch(html, /<h2>ABOUT/);
  assert.match(html, /<h2>Other<\/h2>/);
  assert.match(html, /<dt>Solo exhibitions<\/dt><dd class="c-answer"><p>One<\/p>\n\n<p>Two<\/p>/);
  assert.throws(() => renderTextSections([{ kind: 'text', heading: '', body: 'Valid' }], () => '', 'About'), /heading/);
});

test('DES-CNT-2: Selected press retains every ordered escaped label and destination', async () => {
  const { data, press } = readingFixture();
  const html = await render(data, '/about/selected-press');
  const links = html.match(/data-kind="links">(.*?)<\/section>/)![1];
  const escape = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
  assert.deepEqual([...links.matchAll(/<li><a href="([^"]+)">(.*?)<\/a><\/li>/g)].map(m => [m[1], m[2]]), press.content.values.links.map((v: any) => { const l = v.link ?? v; return [escape(l.href), escape(l.label)]; }));
});
