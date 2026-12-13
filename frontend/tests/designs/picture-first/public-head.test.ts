import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { publicPageHead } from '../../../src/designs/picture-first/public-head.ts';
import { pageContext } from '../../../src/designs/picture-first/templates/page-head.ts';
const fixture = JSON.parse(readFileSync(new URL('../fixtures/mary/cms.json', import.meta.url), 'utf8'));

test('DES-SWT-1 head precedence, defaults and canonical passthrough', () => {
  const site = { ...fixture.site, seo_defaults: { title: 'Default', description: 'Default description' } };
  const page = { ...fixture.pages[0], title: 'Title', seo_title: 'SEO', seo_description: 'Description' };
  const head = () => publicPageHead({ site, page, canonical: 'exact?x=1&y=2' });
  assert.equal(head().ogTitle, 'SEO'); assert.equal(head().description, 'Description');
  page.seo_title = ''; page.seo_description = '';
  assert.equal(head().ogTitle, 'Default'); assert.equal(head().description, 'Default description');
  site.seo_defaults = { title: '', description: '' };
  assert.equal(head().ogTitle, 'Title'); assert.equal(head().description, '');
  page.title = ''; assert.equal(head().ogTitle, site.identity.site_name);
  assert.equal(head().canonical, 'exact?x=1&y=2'); assert.equal(head().ogUrl, head().canonical); assert.equal(head().lang, 'en');
});

test('DES-SWT-1 piece description/title and escaping through rendering', () => {
  const picture = { ...fixture.media[0], title: '<Piece>', description: 'A "quote" & detail', materials: ['  Pastel  ', 'Wood'], size: null };
  const head = publicPageHead({ site: fixture.site, picture, canonical: 'https://example/?a=1&b=2' });
  assert.equal(head.title, `<Piece>, pastel by ${fixture.site.identity.site_name}`);
  assert.equal(head.ogTitle, head.title);
  assert.equal(head.description, picture.description); assert.equal(head.ogDescription, head.description);
  const html = pageContext('<html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head></html>', { head });
  assert.ok(html.includes('&lt;Piece&gt;')); assert.ok(html.includes('A &quot;quote&quot; &amp; detail')); assert.ok(html.includes('?a=1&amp;b=2'));
  picture.description = ''; assert.equal(publicPageHead({ site: fixture.site, picture, canonical: '' }).description, `Pastel by ${fixture.site.identity.site_name}.`);
});
