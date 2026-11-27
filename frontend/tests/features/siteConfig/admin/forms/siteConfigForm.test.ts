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
  assert.deepEqual(parseIdentitySettings(form), { page_design: 'classic', tagline: null });
  form.set('page_design', 'unknown');
  assert.equal(parseIdentitySettings(form).page_design, 'classic');
  assert.match(read('admin/forms/siteConfigForm.ts'), /\.\.\.parseIdentitySettings\(form\)/);
});

test('DES-SET-1 DES-SET-2: controls bind saved values and translated labels', () => {
  const source = read('admin/components/SiteBrandingSection.astro');
  for (const name of ['tagline', 'page_design']) {
    assert.ok(source.includes(`name="${name}"`));
    assert.ok(source.includes(`id="${name}"`));
    assert.ok(source.includes(`site.identity.${name}`));
  }
  assert.match(source, /maxlength=\{120\}/);
  assert.match(source, /selected=\{site.identity.page_design === 'picture_first'\}/);
  for (const key of ['tagline', 'tagline_help', 'page_design', 'page_design_help', 'page_design_classic', 'page_design_picture_first']) assert.ok(source.includes('admin.site_config.branding.' + key));
  for (const label of ['Tagline (optional)', 'Page designs', 'Classic', 'Picture First']) assert.ok(source.includes(label));
});
