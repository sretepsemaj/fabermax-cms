import assert from 'node:assert/strict';
import test from 'node:test';
import { withDrawsEditor } from '../../../support/draws-editor.mjs';

const fixture = new URL('./story-card.astro.txt', import.meta.url);
const names = ['Background', 'Surface', 'Text', 'Soft text', 'Brand', 'Accent', 'Dark'];

function storyControls(page) {
  const card = page.locator('[data-page-section][data-section-id="feature_split"]');
  const group = card.getByRole('group', { name: 'Words colour' });
  const button = name => group.getByRole('button', { name, exact: true });
  async function open(key) {
    await page.goto('http://fixture.test/' + key + '/');
    await page.locator('details').evaluateAll(es => es.forEach(e => e.open = true));
    await card.locator('[data-section-number]').click();
  }
  const labels = () => group.getByRole('button').evaluateAll(es => es.map(e => e.getAttribute('aria-label') || e.textContent));
  return { card, group, button, open, labels };
}

test('DES-CRD-4: the real story card saves low-contrast words and shares recent colours across cards and pages', { timeout: 120000 }, async () => {
  const full = Array.from({ length: 12 }, (_, i) => '#' + String(i).padStart(6, '0'));
  const palette = { background: '#151515', surface: '#222222', text: '#eeeeee', soft_text: '#7e7e7e', brand: '#7f7f7f', accent: '#cedeca', dark: '#000000' };
  const siteConfig = { identity: { look: 'picture_first' }, theme: { colors: { palette }, story_words_colors: full } };
  await withDrawsEditor(fixture, async ({ page, submit, persisted, buildEditor }) => {
    await page.route('**/api/admin/v1/site-config', async route => {
      assert.equal(route.request().method(), 'PATCH');
      const body = route.request().postDataJSON();
      assert.deepEqual(Object.keys(body), ['theme']);
      assert.deepEqual(Object.keys(body.theme), ['story_words_colors']);
      siteConfig.theme.story_words_colors = body.theme.story_words_colors;
      return route.fulfill({ json: { ok: true, data: siteConfig } });
    });
    const { card, group, button, open, labels } = storyControls(page);
    const size = card.getByRole('combobox', { name: 'Words size', exact: true });
    const align = card.getByRole('combobox', { name: 'Words line up', exact: true });
    const status = group.getByRole('status');
    async function pick(hex) {
      const picker = group.locator('input[type=color]');
      await picker.evaluate(el => el.addEventListener('click', event => { event.preventDefault(); el.dataset.opened = 'true'; }, { once: true }));
      await button('Other colour…').click();
      assert.equal(await picker.getAttribute('data-opened'), 'true');
      await picker.evaluate((el, color) => { el.value = color; el.dispatchEvent(new Event('change', { bubbles: true })); }, hex);
      await group.locator('[data-custom-dots] button').first().and(button(hex)).waitFor();
    }
    const saved = async () => (await submit('content', true)).sections.find(s => s.id === 'feature_split').settings;
    await open('pf-content');
    const kept = await saved();
    assert.ok(!['words_align','words_size','words_color'].some(k => k in kept));
    assert.deepEqual(await labels(), ['Same as site', ...names, 'White', ...full, 'Other colour…']);
    for (const value of ['left', 'center']) { await align.selectOption(value); assert.deepEqual(await saved(), { ...kept, words_align: value }); }
    await align.selectOption('');
    for (const value of ['smaller', 'normal', 'larger']) { await size.selectOption(value); assert.deepEqual(await saved(), { ...kept, words_size: value }); }
    await align.selectOption('center');
    await button('Background').click();
    assert.equal(await status.isVisible(), false, 'normal look has a light scene wall, not this dark palette background');
    await button('Text').click();
    assert.ok(await status.isVisible());
    assert.deepEqual(await saved(), { ...kept, words_size: 'larger', words_align: 'center', words_color: palette.text });
    await pick('#fbfbf9');
    assert.deepEqual(siteConfig.theme.story_words_colors, ['#fbfbf9', ...full.slice(0,11)]);
    await pick(full[6]);
    assert.deepEqual(siteConfig.theme.story_words_colors, [full[6], '#fbfbf9', ...full.slice(0,11).filter(c => c !== full[6])]);
    const content = await submit('content', true);
    const second = structuredClone(content.sections.find(s => s.id === 'feature_split'));
    second.id = 'other'; second.settings = {};
    persisted['pf-content'] = { ...content, sections: [...content.sections, second] };
    siteConfig.identity.look = 'own';
    buildEditor();
    await open('pf-content');
    assert.equal(await button(full[6]).getAttribute('aria-pressed'), 'true');
    assert.equal(await align.inputValue(), 'center'); assert.equal(await size.inputValue(), 'larger');
    await button('Background').click(); assert.ok(await status.isVisible(), 'own wall follows palette');
    await button('Text').click(); assert.equal(await status.isVisible(), false);
    // Greys on either side of the 4.5 cutoff: do not round before comparing.
    await button('Soft text').click(); assert.ok(await status.isVisible());
    await button('Brand').click(); assert.equal(await status.isVisible(), false);
    await pick('#56789a');
    await align.selectOption(''); await size.selectOption(''); await button('Same as site').click();
    assert.deepEqual(await saved(), kept);
    const other = page.locator('[data-page-section][data-section-id="other"]');
    await other.locator('[data-section-number]').click();
    assert.ok(await other.getByRole('button', { name: '#56789a', exact: true }).isVisible(), 'other open cards refresh without a reload');
    await other.getByRole('button', { name: '#fbfbf9', exact: true }).click();
    assert.equal((await submit('content', true)).sections.at(-1).settings.words_color, '#fbfbf9');
    await open('pf-contact'); await button('#fbfbf9').click();
    assert.equal((await submit('contact', true)).sections.find(s => s.id === 'feature_split').settings.words_color, '#fbfbf9');
    await open('classic-content'); assert.equal(await group.count(), 1);
    await button('Brand').click(); assert.equal((await saved()).words_color,palette.brand);
  }, { styled: true, siteConfig });
});

test('DES-CRD-5: fixed story dots change only the section colour and yield to exact site colours', { timeout: 180000 }, async () => {
  const palette = { background: '#fffffe', surface: '#efefef', text: '#272727', soft_text: '#666666', brand: '#443322', accent: '#887766', dark: '#101010' };
  const custom = ['#123456', '#ffffff']; // Even an existing white picker entry stays in its original place.
  const siteConfig = { identity: { look: 'picture_first' }, theme: { colors: { palette }, story_words_colors: [...custom] } };
  await withDrawsEditor(fixture, async ({ page, submit, persisted, buildEditor }) => {
    const { group, button, open, labels } = storyControls(page);
    const order = (...fixed) => ['Same as site', ...names, ...fixed, ...custom, 'Other colour…'];
    const status = group.getByRole('status');
    const siteWrites = [];
    await page.route('**/api/admin/v1/site-config', route => {
      if (route.request().method() !== 'GET') siteWrites.push(route.request().method());
      return route.fulfill({ json: { ok: true, data: siteConfig } });
    });
    await open('pf-content');
    for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) {
      await page.setViewportSize(viewport);
      assert.deepEqual(await labels(), order('Black', 'White'));
      for (const [name, rgb] of [['Black', 'rgb(0, 0, 0)'], ['White', 'rgb(255, 255, 255)']]) {
        const dot = button(name);
        assert.ok(await dot.isVisible());
        assert.equal(await dot.getAttribute('title'), name);
        assert.equal(await dot.evaluate(e => getComputedStyle(e).backgroundColor), rgb);
      }
    }

    // Save both pages through the action, then rebuild once with both results.
    const cases = [['content', 'White', '#ffffff'], ['contact', 'Black', '#000000']];
    const originals = {};
    for (const [template, name, color] of cases) {
      const key = 'pf-' + template;
      await open(key);
      originals[key] = await submit(template, true);
      const expected = structuredClone(originals[key]);
      const settings = expected.sections.find(s => s.id === 'feature_split').settings;
      assert.ok(!('words_color' in settings));
      settings.words_color = color;
      await button('White').click();
      assert.equal(await status.innerText(), 'Low contrast: these words may be hard to read.');
      if (name === 'Black') await button('Black').click();
      assert.equal(await status.isVisible(), name === 'White');
      assert.equal(await button(name).getAttribute('aria-pressed'), 'true');
      persisted[key] = await submit(template, true);
      assert.deepEqual(persisted[key], expected);
    }
    buildEditor();
    for (const [template, name] of cases) {
      const key = 'pf-' + template;
      await open(key);
      assert.deepEqual(await labels(), order('Black', 'White'));
      assert.equal(await button(name).getAttribute('aria-pressed'), 'true');
      assert.equal(await status.isVisible(), name === 'White');
      await button('Same as site').click();
      assert.deepEqual(await submit(template, true), originals[key]);
    }

    for (const [text, background, extra] of [
      ['#000000', '#fffffe', ['White']],
      ['#272727', '#FFFFFF', ['Black']],
      ['#000000', '#FFFFFF', []],
    ]) {
      Object.assign(palette, { text, background });
      buildEditor();
      await open('pf-content');
      assert.deepEqual(await labels(), order(...extra));
      assert.equal(await button('Text').getAttribute('data-dot'), text);
      assert.equal(await button('Background').getAttribute('data-dot'), background.toLowerCase());
    }
    assert.deepEqual(siteWrites, []);
  }, { styled: true, siteConfig });
});
