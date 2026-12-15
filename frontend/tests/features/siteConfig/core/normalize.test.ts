import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { normalizeIdentitySettings } from '../../../../src/features/siteConfig/core/identitySettings.ts';

test('DES-SET-1 DES-SET-2: defaults, choices and trimmed optional tagline', () => {
  for (const page_design of [undefined, null, 'bad', 'classic', 'picture_first']) {
    for (const tagline of [undefined, null, '', ' \n', '  Art  ']) {
      assert.deepEqual(normalizeIdentitySettings({ page_design, tagline }), {
        page_design: page_design === 'picture_first' ? page_design : 'classic',
        look: 'picture_first',
        tagline: tagline?.trim() || null,
      });
    }
  }
  const source = readFileSync(new URL('../../../../src/features/siteConfig/core/normalize.ts', import.meta.url), 'utf8');
  assert.match(source, /\.\.\.normalizeIdentitySettings\(identity\)/);
  for (const key of ['site_name', 'logo_path', 'logo_media_key', 'logo_alt_text']) assert.ok(source.includes(key));
});
