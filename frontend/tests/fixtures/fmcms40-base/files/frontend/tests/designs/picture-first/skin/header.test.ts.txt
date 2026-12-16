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

test('DES-HDR-1: the footer hides the written name when its settings say so', async () => {
  const name = fixture.site.identity.site_name;
  for (const path of ['/pastels', '/about', '/contact']) {
    const hidden = (await html(withLogo(), path, { footer: { show_site_name: false } })).match(/<footer class="s-foot">(.*?)<\/footer>/)?.[1] ?? '';
    assert.ok(hidden.startsWith('<nav aria-label="Pages">'), `${path}: footer starts with the page links`);
    assert.ok(!hidden.includes(name), `${path}: name hidden`);
    const shown = (await html(withLogo(), path, { footer: { show_site_name: true } })).match(/<footer class="s-foot">(.*?)<\/footer>/)?.[1] ?? '';
    assert.ok(shown.includes(`<a class="s-name" href="/">${name}</a>`), `${path}: name shown`);
  }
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
  const screens = [{ name: 'phone', media: [], height: 844 }, { name: 'tablet', media: ['tablet'], height: 1180 }, { name: 'short sideways', media: ['sideways'], height: 390 }, { name: 'tall sideways', media: ['sideways'], height: 820 }, { name: 'laptop', media: ['sideways', 'laptop'], height: 900 }];
  const size = (selector: string, property: string, applies: string[], height: number) => {
    let value: number | undefined;
    const visit = (css: string) => {
      for (let start = 0; start < css.length;) {
        const open = css.indexOf('{', start); if (open < 0) break;
        let end = open + 1, depth = 1;
        while (end < css.length && depth) { if (css[end] === '{') depth++; if (css[end] === '}') depth--; end++; }
        const selectorText = css.slice(start, open).trim(), body = css.slice(open + 1, end - 1);
        if (selectorText.startsWith('@media')) {
          const media = selectorText.match(/\(--(\w+)\)/)?.[1];
          const max = selectorText.match(/max-height:\s*(\d+)px/)?.[1];
          if (media && applies.includes(media) && (max === undefined || height <= Number(max))) visit(body);
        } else if (selectorText.split(',').some(s => s.trim() === selector)) {
          const found = body.match(new RegExp(`${property}:\\s*([\\d.]+)rem`));
          if (found) value = Number(found[1]);
        }
        start = end;
      }
    };
    visit(base);
    assert.ok(value !== undefined, `${selector} ${property}`);
    return value!;
  };
  for (const screen of screens) {
    const logo = size('.s-logo img', 'height', screen.media, screen.height), title = size('.s-title h1', 'font-size', screen.media, screen.height);
    assert.ok(title <= logo, `${screen.name}: title ${title}rem is larger than the logo ${logo}rem`);
    assert.equal(logo, screen.height === 390 ? 2.5 : screen.name === 'phone' ? 3.3 : screen.name === 'tall sideways' ? 3.4 : 4.2);
  }
  // A logo stored on a white box takes the wall colour with plain filters, which every
  // browser engine applies (WebKit ignored a blend mode combined with a filter).
  assert.match(base, /\.s-logo img \{[^}]*filter: brightness\(0\.984\);/);
  assert.doesNotMatch(base, /prefers-color-scheme/);
  assert.match(base, /color-scheme: light;/);
  assert.doesNotMatch(base, /mix-blend-mode/);
});
