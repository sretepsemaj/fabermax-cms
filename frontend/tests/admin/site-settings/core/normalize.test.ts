import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { normalizeIdentitySettings } from '../../../../src/admin/site-settings/core/identitySettings.ts';

test('DES-ONE-1 DES-SET-2: canonical design and trimmed optional tagline', () => {
  for (const page_design of [undefined, null, 'bad', 'classic', 'picture_first']) {
    for (const tagline of [undefined, null, '', ' \n', '  Art  ']) {
      assert.deepEqual(normalizeIdentitySettings({ page_design, tagline }), {
        page_design: 'picture_first',
        look: 'picture_first',
        tagline: tagline?.trim() || null,
      });
    }
  }
  const source = readFileSync(new URL('../../../../src/admin/site-settings/core/normalize.ts', import.meta.url), 'utf8');
  assert.match(source, /\.\.\.normalizeIdentitySettings\(identity\)/);
  for (const key of ['site_name', 'logo_path', 'logo_media_key', 'logo_alt_text']) assert.ok(source.includes(key));
});
