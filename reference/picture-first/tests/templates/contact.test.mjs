import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderContentContact } from '../../src/templates/content/index.ts';
import { setup } from '../generator/media-support.mjs';

test('contact validates nested fields and preserves escaped static details', async () => {
  const f = await setup();
  try {
    const page = f.pages.find(p => p.view === 'contact');
    const c = { ...page.content, details: [{ label: '<Email>', text: 'One\n\nTwo & three' }], emailLink: 'mailto:a@example.test?subject=Hello%20there' };
    const before = structuredClone(c);
    const render = (value, callback = i => '/media/' + i.original) => renderContentContact(f.site, f.library, value, callback);
    const html = await render(c);
    assert.match(html, /&lt;Email&gt;/);
    assert.match(html, /One\n\nTwo &amp; three/);
    assert.deepEqual(c, before);
    await render({ ...c, intro: undefined, details: [] });
    for (const emailLink of ['mailto:', 'mailto:?subject=x', 'x@example.test', 'https://example.test', 'mailto:a\\b']) await assert.rejects(() => render({ ...c, emailLink }), /emailLink/);
    for (const details of [[null], [[]], [{ label: '', text: 'x' }], [{ label: 'x', text: null }]]) await assert.rejects(() => render({ ...c, details }), /details/);
    await assert.rejects(() => render(c, () => ''), /image URL/);
    await assert.rejects(() => render(c, () => { throw Error('callback sentinel'); }), /callback sentinel/);
  } finally { await f.close(); }
});
