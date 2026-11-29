import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage } from '../../../../src/designs/picture-first/site.ts';
import base from '../../../../src/designs/picture-first/skin/base.css.ts';

const fixture = JSON.parse(readFileSync(new URL('../../fixtures/mary/cms.json', import.meta.url), 'utf8'));
const withLogo = (alt: string | null = null) => {
  const data = structuredClone(fixture);
  data.site.identity.logo_path = '/media/sites/mary/images/logo/webp/logo.webp';
  data.site.identity.logo_alt_text = alt;
  return data;
};
const html = async (data: any, path: string, extra = {}) => {
  const result = await renderSitePage({ ...data, path, ...extra });
  assert.equal(result.kind, 'page', `${path}: ${JSON.stringify(result).slice(0, 200)}`);
  return result.kind === 'page' ? result.html : '';
};
const paths = ['/', '/pastels', '/about', '/contact'];

test('DES-HDR-1: the logo replaces the name in every header, served like other pictures', async () => {
  const data = withLogo();
  const name = data.site.identity.site_name;
  for (const path of paths) {
    const doc = await html(data, path, { imageUrl: (p: string) => `https://cdn.example${p}` });
    const header = doc.match(/<header class="[sh]-head">(.*?)<\/header>/)?.[1] ?? '';
    assert.equal(header.match(/<a class="s-name s-logo" href="\/"><img src="https:\/\/cdn\.example\/media\/sites\/mary\/images\/logo\/webp\/logo\.webp" alt="([^"]+)"><\/a>/)?.[1], name, path);
    assert.ok(!header.includes(`>${name}</a>`), `${path}: written name still in header`);
    const footer = doc.match(/<footer class="s-foot">(.*?)<\/footer>/)?.[1];
    if (footer !== undefined) assert.ok(footer.includes(`<a class="s-name" href="/">${name}</a>`), `${path}: footer keeps the name`);
  }
  assert.match(await html(withLogo('Mary Silverwood logo'), '/about'), /<img src="[^"]+" alt="Mary Silverwood logo">/);
});

test('DES-HDR-1: Menu opens every page link under the header without script', async () => {
  for (const path of ['/pastels', '/about', '/contact']) {
    const doc = await html(fixture, path);
    const menu = doc.match(/<details class="menu"><summary>Menu<\/summary><div class="s-menu">(.*?)<\/div><\/details>/)?.[1];
    assert.ok(menu !== undefined, path);
    const wide = [...(doc.match(/<nav class="s-nav"[^>]*>(.*?)<details/)?.[1] ?? '').matchAll(/href="([^"]+)"/g)].map(m => m[1]);
    assert.deepEqual([...menu!.matchAll(/href="([^"]+)"/g)].map(m => m[1]), wide, path);
    assert.ok(wide.length > 0);
    if (wide.includes(path)) assert.match(menu!, new RegExp(`class="on" aria-current="page" href="${path}"`));
  }
});

test('DES-HDR-1: without a logo the header still shows the written name', async () => {
  for (const path of paths) {
    const doc = await html(fixture, path);
    assert.doesNotMatch(doc.match(/<header class="[sh]-head">.*?<\/header>/)?.[0] ?? '', /s-logo|<img/, path);
    assert.ok(doc.includes(`<a class="s-name" href="/">${fixture.site.identity.site_name}</a>`), path);
  }
});

test('DES-HDR-1: page titles are never larger than the logo on any screen', () => {
  // Last value wins in source order; laptop is also sideways, as the screen queries say.
  const screens: Record<string, string[]> = { phone: [], tablet: ['tablet'], sideways: ['sideways'], laptop: ['sideways', 'laptop'] };
  const size = (selector: string, property: string, applies: string[]) => {
    let value: number | undefined;
    const block = /(?:@media \(--(\w+)\) \{\s*)?([^{}@]+)\{([^{}]*)\}/g;
    for (const [, media, selectors, body] of base.matchAll(block)) {
      if (media !== undefined && !applies.includes(media)) continue;
      if (!selectors.split(',').some(s => s.trim() === selector)) continue;
      const found = body.match(new RegExp(`${property}:\\s*([\\d.]+)rem`));
      if (found) value = Number(found[1]);
    }
    assert.ok(value !== undefined, `${selector} ${property}`);
    return value!;
  };
  for (const [screen, applies] of Object.entries(screens)) {
    const logo = size('.s-logo img', 'height', applies), title = size('.s-title h1', 'font-size', applies);
    assert.ok(title <= logo, `${screen}: title ${title}rem is larger than the logo ${logo}rem`);
  }
  // A logo stored on a white box takes the wall colour with plain filters, which every
  // browser engine applies (WebKit ignored a blend mode combined with a filter).
  assert.match(base, /\.s-logo img \{[^}]*filter: brightness\(0\.984\);/);
  assert.doesNotMatch(base, /prefers-color-scheme/);
  assert.match(base, /color-scheme: light;/);
  assert.doesNotMatch(base, /mix-blend-mode/);
});
