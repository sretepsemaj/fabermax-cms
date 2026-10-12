// DOM-level regression against Astro-rendered editor HTML; not a browser check.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import vm from 'node:vm';

const [frontend, domRoot, htmlPath, payloadPath] = process.argv.slice(2);
const ts = createRequire(join(frontend, 'package.json'))('typescript');
const { JSDOM } = createRequire(join(domRoot, 'resolver.cjs'))('jsdom');
const payload = JSON.parse(readFileSync(payloadPath, 'utf8'));
const dom = new JSDOM(readFileSync(htmlPath, 'utf8'), { runScripts: 'outside-only' });
const context = dom.getInternalVMContext();
// Only synthetic IDs are used. No DOM resources/scripts are automatically loaded.
context.CSS = { escape: (value) => String(value).replace(/[^\w-]/g, (c) => `\\${c}`) };
function evaluate(relative, require = () => { throw new Error('Unexpected import'); }) {
  const source = readFileSync(join(frontend, relative), 'utf8');
  const output = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
  context.exports = {};
  context.require = require;
  vm.runInContext(output, context);
  return context.exports;
}
const fields = evaluate('src/features/pages/templates/home/sections/statement.ts');
const { initPageSectionsEditor } = evaluate('src/features/pages/sections/admin/pageSectionsEditorClient.ts', (name) => {
  assert.equal(name, '../../templates/home/sections/statement');
  return fields;
});
initPageSectionsEditor(dom.window.document);
const document = dom.window.document;
const editor = document.querySelector('[data-page-sections-editor]');
const saved = () => JSON.parse(editor.querySelector('#contentJson').value);
const changed = (node) => node.dispatchEvent(new dom.window.Event('change', { bubbles: true }));
const submitted = () => editor.closest('form').dispatchEvent(new dom.window.Event('submit', { bubbles: true, cancelable: true }));
const statement = editor.querySelector('[data-section-editor-card][data-section-id="sec_home_statement"]');
const expected = payload.content.sections[0].content;
for (const { key } of fields.HOME_STATEMENT_FIELDS) assert.equal(saved().sections[0].content[key], expected[key]);
assert.equal(saved().sections[0].layout, 'hero.statement');
assert(!statement.querySelector('[data-hero-statement-fields]').classList.contains('hidden'));
assert(statement.querySelector('[data-hero-standard-fields]').classList.contains('hidden'));
assert.deepEqual(saved().sections.slice(1), payload.content.sections.slice(1));

// Edits preserve punctuation, Unicode, leading/trailing whitespace and line breaks.
for (const { key } of fields.HOME_STATEMENT_FIELDS) {
  const input = statement.querySelector(`[data-section-field="${key}"]`);
  input.value = `  ${expected[key]}\n“verbatim” & <not markup>  `;
  changed(input);
  submitted();
  assert.equal(saved().sections[0].content[key], input.value);
  input.value = expected[key];
}
submitted();

// Toggling the layout must not lose either set of content or their edit controls.
const layout = statement.querySelector('[data-section-layout-select]');
layout.value = 'hero.image_right';
changed(layout);
assert(statement.querySelector('[data-hero-statement-fields]').classList.contains('hidden'));
assert(!statement.querySelector('[data-hero-standard-fields]').classList.contains('hidden'));
layout.value = 'hero.statement';
changed(layout);
for (const { key } of fields.HOME_STATEMENT_FIELDS) assert.equal(saved().sections[0].content[key], expected[key]);
assert.deepEqual(saved().sections.slice(1), payload.content.sections.slice(1));

// Linked-heading layout reuses the ordinary headline/primary-action controls.
// Switching layouts must preserve both the target and any stored image fields.
const hero = editor.querySelector(`[data-section-editor-card][data-section-id="${payload.content.sections[1].id}"]`);
const heroLayout = hero.querySelector('[data-section-layout-select]');
assert(heroLayout.querySelector('option[value="hero.link"]'));
const headline = hero.querySelector('[data-section-field="headline"]');
const target = hero.querySelector('[data-section-action="primary_action"] [data-section-action-field="href"]');
const originalHeadline = headline.value, originalTarget = target.value, originalLayout = heroLayout.value;
heroLayout.value = 'hero.link';
headline.value = 'Editable linked heading';
target.value = '/writing';
changed(heroLayout);
submitted();
assert.equal(saved().sections[1].layout, 'hero.link');
assert.equal(saved().sections[1].content.headline, headline.value);
assert.equal(saved().sections[1].content.primary_action.href, '/writing');
heroLayout.value = 'hero.image_right';
changed(heroLayout);
assert.equal(saved().sections[1].content.primary_action.href, '/writing');
assert.deepEqual(saved().sections[1].content.image, payload.content.sections[1].content.image);
heroLayout.value = originalLayout;
headline.value = originalHeadline;
target.value = originalTarget;
changed(heroLayout);
submitted();
assert.deepEqual(saved().sections.slice(1), payload.content.sections.slice(1));

// Exercise the actual Add Section click path, not just the server-rendered form.
const type = editor.querySelector('[data-section-type-select]');
type.value = 'hero';
changed(type);
const picker = editor.querySelector('[data-section-picker-card] [data-section-layout-select]');
picker.value = 'hero.statement';
changed(picker);
editor.querySelector('[data-add-page-section]').click();
const cards = editor.querySelectorAll('[data-section-editor-card]');
const added = cards[cards.length - 1];
for (const { key } of fields.HOME_STATEMENT_FIELDS) {
  const input = added.querySelector(`[data-section-field="${key}"]`);
  assert(input, `New-section editor missing ${key}`);
  input.value = expected[key];
  changed(input);
}
submitted();
assert.equal(saved().sections.length, 4);
assert.equal(saved().sections[3].layout, 'hero.statement');
for (const { key } of fields.HOME_STATEMENT_FIELDS) assert.equal(saved().sections[3].content[key], expected[key]);
assert.deepEqual(saved().sections.slice(1, 3), payload.content.sections.slice(1));
dom.window.close();
console.log('PASS CP5 editor: initial save, verbatim editing, layout switching, dynamic addition, legacy sections preserved, linked-heading controls round-trip (DOM-level, not browser)');
