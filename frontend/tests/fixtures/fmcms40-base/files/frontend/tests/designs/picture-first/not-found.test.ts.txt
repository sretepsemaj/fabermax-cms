import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderNotFound } from '../../../src/designs/picture-first/templates/not-found.ts';

const fixture = JSON.parse(readFileSync(new URL('../fixtures/mary/cms.json', import.meta.url), 'utf8'));

test('DES-ALL-1: portable not-found preserves escaping, prefix, logo/footer settings and immutable inputs', () => {
  const input = structuredClone(fixture);
  const photo = input.media.find((item: { media_type: string; file_path: string }) => item.media_type === 'image' && item.file_path);
  assert.ok(photo);
  input.site.identity.site_name = '<Artist & friends>';
  input.site.identity.logo_path = photo.file_path;
  input.site.identity.logo_alt_text = 'Artist "logo"';
  const before = JSON.stringify(input);
  const html = renderNotFound({ site: input.site, pages: input.pages, path: '/missing',
    href: path => '/base' + path, imageUrl: path => '/pictures' + path, footer: { show_site_name: false } });
  assert.match(html, /<h1>Page not found<\/h1>/);
  assert.match(html, /href="\/base\/">Home<\/a>/);
  assert.ok(html.includes(`src="/pictures${photo.file_path}"`));
  assert.match(html, /alt="Artist &quot;logo&quot;"/);
  assert.doesNotMatch(html, /<Artist & friends>/);
  assert.doesNotMatch(html.split('<footer')[1], /class="s-name"/);
  assert.equal(JSON.stringify(input), before);
  delete input.site.identity.logo_path;
  const empty = renderNotFound({ site: input.site, path: '/missing' });
  assert.match(empty, /&lt;Artist &amp; friends&gt;/);
  assert.match(empty, /<footer class="s-foot">/);
  assert.match(empty, /href="\/">Home/);
});
