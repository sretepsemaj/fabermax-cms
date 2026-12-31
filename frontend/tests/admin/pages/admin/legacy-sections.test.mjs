import test from 'node:test';
import assert from 'node:assert/strict';
import { withDrawsEditor } from '../../../support/draws-editor.mjs';

import examples from './legacy-pages.json' with { type: 'json' };
import draws from '../../../../src/site/draws.json' with { type: 'json' };

// The fixture mounts the real EditPage. Classic is the operator and pf the owner;
// both use the same drawing capabilities despite the different saved settings.
test('DES-ORG-4 DES-ONE-2: legacy cards stay read-only through edit, removal, Undo and action reload', { timeout: 240000 }, async () => {
  const initialPages = {};
  for (const design of ['pf', 'classic']) for (const [template, content] of Object.entries(examples)) {
    initialPages[`${design}-${template}`] = { content };
  }
  await withDrawsEditor(new URL('./draws-editor.astro.txt', import.meta.url), async ({ page, submit, persisted, buildEditor }) => {
    async function open(key, id) {
      await page.goto(`http://fixture.test/${key}/`, { timeout: 10000 });
      await page.locator('[data-page-sections-editor][data-initialized="true"]').waitFor();
      await page.locator('details').evaluateAll(nodes => nodes.forEach(node => { node.open = true; }));
      const item = page.locator(`[data-page-section][data-section-id="${id}"]`);
      await item.locator('[data-section-summary-panel]').click();
      const card = item.locator('[data-section-editor-card]');
      assert.ok(await card.isVisible());
      assert.match(await card.innerText(), /doesn't show this section/);
      assert.equal(await card.locator('input:not([type=hidden]):enabled:not([readonly]), select:enabled, textarea:enabled:not([readonly]), [contenteditable=true]').count(), 0);
      return item;
    }
    for (const [key, { content }] of Object.entries(initialPages)) {
      const template = key.split('-')[1], legacy = content.sections.at(-1);
      const item = await open(key, legacy.id);
      const registry = JSON.parse(await page.locator('[data-page-sections-editor]').getAttribute('data-section-registry'));
      for (const type of Object.keys(registry)) {
        assert.ok(type === 'slot_section' || type in draws.write[template === 'home' ? 'home' : 'story'], `${template} offers ${type}`);
      }
      assert.deepEqual(await submit(template, true), content);
      const expected = structuredClone(content);
      if (template !== 'home') {
        const neighbor = page.locator(`[data-page-section][data-section-id="${expected.sections[0].id}"]`);
        await neighbor.locator('[data-section-summary-panel]').click();
        // DES-ONE-5: the neighbour is a slot section; the older card beside it stays read-only.
        expected.sections[0].content.values.body = 'Changed only these words';
        await neighbor.locator('[data-slot-value="body"] textarea').fill(expected.sections[0].content.values.body);
        assert.deepEqual(await submit(template, true), expected);
      }
      await item.locator('[data-section-delete]').click();
      assert.deepEqual((await submit(template, true)).sections, expected.sections.slice(0, -1));
      await page.locator('[data-section-undo]').click();
      const saved = await submit(template, true);
      assert.deepEqual(saved, expected);
      persisted[key] = { content: saved };
    }
    buildEditor(); // Reopen what the action actually sent, not the starting fixture.
    for (const [key, { content }] of Object.entries(persisted)) {
      await open(key, content.sections.at(-1).id);
      assert.deepEqual(await submit(key.split('-')[1], true), content);
    }
  }, { initialPages });
});
