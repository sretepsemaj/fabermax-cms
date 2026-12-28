import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { normalizeIdentitySettings, parseIdentitySettings } from '../../../../../src/features/siteConfig/core/identitySettings.ts';
const read = (path: string) => readFileSync(new URL('../../../../../src/features/siteConfig/' + path, import.meta.url), 'utf8');

test('DES-SET-1 DES-SET-2: untouched saved form retains settings on unrelated save', () => {
  for (const page_design of ['classic', 'picture_first']) {
    const saved = normalizeIdentitySettings({ page_design, tagline: '  Studio  ' });
    const form = new FormData();
    for (const [key, value] of Object.entries(saved)) form.set(key, value ?? '');
    form.set('site_name', 'Changed');
    assert.deepEqual(parseIdentitySettings(form), saved);
    form.set('tagline', ' \n');
    assert.equal(parseIdentitySettings(form).tagline, null);
  }
  const form = new FormData();
  assert.deepEqual(parseIdentitySettings(form), { page_design: 'picture_first', tagline: null });
  form.set('page_design', 'classic');
  assert.equal(parseIdentitySettings(form).page_design, 'picture_first');
  assert.match(read('admin/forms/siteConfigForm.ts'), /\.\.\.parseIdentitySettings\(form\)/);
});

test('DES-SET-1 DES-SET-2: controls bind saved values and translated labels', () => {
  const source = read('admin/components/SiteBrandingSection.astro');
  for (const name of ['tagline', 'look']) {
    assert.ok(source.includes(`name="${name}"`));
    assert.ok(source.includes(`id="${name}"`));
    assert.ok(source.includes(`site.identity.${name}`));
  }
  assert.match(source, /maxlength=\{120\}/);
  assert.doesNotMatch(source, /name="page_design"|Page designs/);
  for (const key of ['tagline', 'tagline_help']) assert.ok(source.includes('admin.site_config.branding.' + key));
  assert.ok(source.includes('Tagline (optional)'));
});
