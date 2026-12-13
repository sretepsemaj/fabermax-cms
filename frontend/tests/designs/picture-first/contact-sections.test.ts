import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { mapSections } from '../../../src/designs/picture-first/sections.ts';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { readingFixture } from './content-reading-fixture.ts';
import { renderContentStory } from '../../../src/designs/picture-first/templates/content/index.ts';
import { site, library, imageUrl } from './templates/fixture.ts';

const original = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
const frozen = JSON.stringify(original);
const slot = (values: any, layout = 'contact_visit') => ({ id: 'test', type: 'slot_section', layout: 'slot_section.' + layout, content: { values } });
const text = (body: string) => slot({ body }, 'text');
const main = (html: string) => html.match(/<main>([\s\S]*?)<\/main>/)![1];
function fixture(sections: any[], template = 'contact') {
  const data = structuredClone(original), page = data.pages.find((p: any) => p.path === '/contact');
  page.template = template; page.content.sections = sections;
  return { data, page };
}
async function render(data: any, extra = {}) {
  const before = JSON.stringify(data);
  const result = await renderSitePage({ ...data, path: '/contact', ...extra });
  assert.equal(result.kind, 'page', JSON.stringify(result));
  assert.equal(JSON.stringify(data), before);
  if (result.kind !== 'page') throw Error('Not Picture First');
  return result.html;
}

test('DES-CON-2: Mary moved contact stays Picture First in saved order without mutation', async () => {
  const { data, contact } = readingFixture();
  const [visit] = contact.content.sections.splice(0, 1); contact.content.sections.push(visit);
  const html = main(await render(data));
  assert.ok(html.indexOf('I started representing Mary') < html.indexOf('mailto:'));
  assert.equal(JSON.stringify(original), frozen);
  const typed = fixture([
    { type: 'contact_intro', layout: 'contact_intro.left', content: { heading: 'Typed introduction', body: 'Saved typed prose' } },
    { type: 'contact_details', layout: 'contact_details.left', content: { email: 'typed@example.test', phone: '(555) 123-4567', location: 'Saved typed address' } },
  ]).data;
  const legacy = main(await render(typed));
  for (const value of ['Typed introduction', 'Saved typed prose', 'mailto:typed@example.test', 'tel:5551234567', '(555) 123-4567', 'Saved typed address']) assert.ok(legacy.includes(value));
});

test('DES-CON-2: optional, repeated, empty and phone-only contact on both page templates', async () => {
  for (const template of ['content', 'contact']) {
    const before = text('BEFORE'), after = text('AFTER');
    const baseline = main(await render(fixture([before, after], template).data));
    for (const empty of [{}, { title: '', name: '', intro: '', photo: null, email: '', phone: null, address: '', hours: '', reach_label: '', address_label: '', hours_label: '', socials: [{ link: null }], action: '' }]) {
      assert.equal(main(await render(fixture([before, slot(empty), after], template).data)), baseline);
    }
    const phone = slot({ phone: { label: 'CALL', href: 'tel:+15551234567' } });
    const only = main(await render(fixture([phone], template).data));
    assert.equal(only.replace(/<[^>]*>/g, '').trim(), 'CALL');
    assert.match(only, /<a href="tel:\+15551234567">CALL<\/a>/);
    assert.doesNotMatch(only, /<img|<h\d|mailto:/);
    const html = main(await render(fixture([before, phone, after, slot({ name: 'LAST' })], template).data));
    const positions = ['BEFORE', 'CALL', 'AFTER', 'LAST'].map(v => html.indexOf(v));
    assert.ok(positions.every((p, i) => p >= 0 && (!i || p > positions[i - 1])));
    assert.ok(await render(fixture([], template).data));
  }
});

test('DES-CON-2 DES-PAG-1: every supplied contact field, escaping, callbacks and page identity', async () => {
  const legacy = original.pages.find((p: any) => p.path === '/contact').content.sections[0].content.values;
  const values = { title: 'Section <&>', name: 'Name <script> & "quoted"', intro: 'Intro <&>',
    photo: { ...legacy.photo, alt: 'Photo <&>' }, reach_label: 'Reach <&>',
    email: { label: 'Mail <&>', href: 'mailto:artist@example.test' }, phone: { label: 'Call <&>', href: 'tel:+15551234567' },
    address_label: 'Find <&>', address: 'Address <&>', hours_label: 'When <&>', hours: 'Appointment <&>',
    socials: [1, 2, 3].map(n => ({ link: { label: `Social ${n} <script> &`, href: `https://example.test/${n}?a=1&b=2` } })),
    action: { label: 'Book <&>', href: '/about' } };
  const { data, page } = fixture([slot(values)], 'content'); page.seo_title = 'Page identity';
  const options = { page: { description: 'Description <&>', canonical: 'https://example.test/contact', ogTitle: 'Share title', ogDescription: 'Share description', ogUrl: 'https://example.test/share-contact' }, href: (p: string) => '/base' + p, imageUrl: (p: string) => '/images' + p };
  const html = await render(data, options), body = main(html);
  for (const label of ['Section', 'Intro', 'Reach', 'Mail', 'Call', 'Find', 'Address', 'When', 'Appointment', 'Book']) assert.ok(body.includes(label + ' &lt;&amp;&gt;'));
  assert.match(body, /Name &lt;script&gt; &amp; &quot;quoted&quot;/);
  assert.match(body, /Social 3 &lt;script&gt; &amp;/);
  assert.match(body, /alt="Photo &lt;&amp;&gt;"/);
  assert.match(body, /src="\/images\/media/);
  assert.match(body, /href="\/base\/about"/);
  assert.match(body, /https:\/\/example.test\/1\?a=1&amp;b=2/);
  assert.doesNotMatch(body, /<script/);
  assert.match(html, /<title>Page identity<\/title>/);
  assert.match(html, /Description &lt;&amp;&gt;/);
  assert.match(html, /https:\/\/example.test\/contact/);
  assert.match(html, /property="og:title" content="Share title"/);
  assert.match(html, /name="twitter:description" content="Share description"/);
  const noContact = structuredClone(data); noContact.pages.find((p: any) => p.path === '/contact').content.sections = [];
  const headTags = (doc: string) => doc.match(/<head>([\s\S]*?)<style>/)![1];
  assert.equal(headTags(html), headTags(await render(noContact, options)));
  const mapped = mapSections(page, fromCms(data.site, data.pages, data.media).library, data.media);
  assert.equal(mapped.story.textSections![0].kind, 'contact');
});

test('DES-CON-2: contact does not reorder or count against supported picture scenes', async () => {
  const scenes = original.pages.find((p: any) => p.path === '/about').content.sections.find((s: any) => s.layout === 'slot_section.picture_scenes');
  const picture = structuredClone(scenes); picture.content.values.title = ''; picture.content.values.sections = picture.content.values.sections.slice(0, 1);
  assert.equal(main(await render(fixture([picture, slot({})], 'content').data)), main(await render(fixture([picture], 'content').data)));
  const data = fixture([slot({ name: 'FIRST CONTACT' }), picture, slot({ name: 'MIDDLE CONTACT' }), picture, text('LAST TEXT')], 'content').data;
  const html = main(await render(data));
  const firstImage = html.indexOf('<img'), secondImage = html.indexOf('<img', firstImage + 1);
  assert.ok(html.indexOf('FIRST CONTACT') < firstImage);
  assert.ok(firstImage < html.indexOf('MIDDLE CONTACT') && html.indexOf('MIDDLE CONTACT') < secondImage);
  assert.ok(secondImage < html.indexOf('LAST TEXT'));
  const ordered = fixture([text('Now supported'), picture], 'content').data;
  const orderedHtml = main(await render(ordered));
  assert.ok(orderedHtml.indexOf('Now supported') < orderedHtml.indexOf('<img'));
});

test('DES-CON-1 DES-CON-2: malformed populated and nested unsafe values are not empty', async () => {
  for (const values of [ { unknown: '' }, { name: 42 }, { intro: false }, { photo: [] }, { phone: {} }, { email: { label: 'Wrong', href: 'https://example.test' } },
    { email: { label: 'Wrong', href: 'mailto:"bad"@example.test' } }, { phone: { label: 'Wrong', href: 'tel:+1++2' } },
    { email: { label: 'Wrong', href: 'mailto:not-email' } }, { phone: { label: 'Wrong', href: 'mailto:a@example.test' } },
    { socials: false }, { socials: [{ unexpected: '' }] }, { socials: [{ link: { label: 'Unsafe', href: 'javascript:alert(1)' } }] },
    { action: { label: 'Unsafe', href: '//evil.test' } }, { socials: [{ link: { label: 'Unsafe', href: 'https://example.test/\nattack' } }] } ]) {
    const data = fixture([slot(values)]).data;
    assert.equal((await renderSitePage({ ...data, path: '/contact' })).kind, 'classic', JSON.stringify(values));
  }
  await assert.rejects(renderContentStory(site, library, { title: 'Page', sections: [{ number: 1, body: 'Picture', image: library.images[0].id }], textSections: [{ kind: 'text', body: 'Prose' }], order: [{ kind: 'text', index: 1 }, { kind: 'picture', index: 0 }] }, imageUrl, d => d.original), /invalid section order entry/);
  for (const contact of [{ kind: 'contact', phone: { label: 'bad', address: 'https://example.test' } }, { kind: 'contact', socials: [{ label: 'bad', address: 'javascript:alert(1)' }] }, { kind: 'contact', name: 42 }]) {
    await assert.rejects(renderContentStory(site, library, { title: 'Page', sections: [], textSections: [contact as any] }, imageUrl, d => d.original));
  }
});
