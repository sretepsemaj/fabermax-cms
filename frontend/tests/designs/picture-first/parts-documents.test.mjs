import test from 'node:test';
import assert from 'node:assert/strict';
import {partDocuments} from './parts-documents.mjs';

test('DES-PRT-2: site and export compose shared chrome on all page kinds', {timeout:120000}, async () => {
  await partDocuments((label,key,html,data) => {
    const header = html.match(/<header\b[^]*?<\/header>/)?.[0];
    assert.ok(header, `${label} ${key}`);
    assert.match(html, /<footer\b/);
    if (label === 'Mary') return;
    assert.match(header, /Joyce &amp; Gallery/);
    assert.equal(header.includes('brand.svg'), Boolean(data.site.identity.logo_path));
    assert.equal(html.includes('data-site-look="own"'), data.site.identity.look === 'own');
    if (key.endsWith(' /') && label.startsWith('doors/')) assert.match(html, /class="h-door-list"/);
  });
});
