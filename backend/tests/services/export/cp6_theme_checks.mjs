import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import vm from 'node:vm';
const frontend = process.argv[2];
const ts = createRequire(join(frontend, 'package.json'))('typescript');
const source = readFileSync(join(frontend, 'src/features/siteConfig/core/theme/webFonts.ts'), 'utf8');
const context = { exports: {} };
vm.runInNewContext(ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS } }).outputText, context);
const selected = context.exports.selectedWebFontStylesheets;
assert.equal(selected({primary:'Georgia, serif',brand:'system-ui, sans-serif',nav:'Arial'}).length, 0);
const fonts = selected({primary:'Roboto, sans-serif',brand:'"Rubik Storm", sans-serif',nav:'Roboto'});
assert.equal(fonts.length, 2);
assert(fonts.some(href => href.includes('Rubik+Storm')));
assert.equal(selected({primary:'Montserrat',brand:'Namdhinggo',nav:'Arial'}).length, 2);
assert.equal(selected({primary:'https://example.test/evil.css',brand:'',nav:''}).length, 0);
const { theme } = JSON.parse(readFileSync(new URL('../../fixtures/content_proposals/cp6/site-theme.patch.json', import.meta.url), 'utf8'));
function luminance(hex) {
  const channels = hex.slice(1).match(/../g).map(value => parseInt(value, 16) / 255).map(value => value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
  return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
}
for (const [foreground, background] of [
  [theme.colors.page.text, theme.colors.page.bg], [theme.colors.page.text_muted, theme.colors.page.bg],
  [theme.colors.page.text_muted, theme.colors.page.panel], [theme.colors.header.text, theme.colors.header.bg],
  [theme.colors.footer.text, theme.colors.footer.bg], [theme.colors.button.text, theme.colors.button.bg],
  [theme.colors.button.text_hover, theme.colors.button.bg_hover],
]) {
  const [light, dark] = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  assert((light + 0.05) / (dark + 0.05) >= 4.5, `Insufficient text contrast: ${foreground} / ${background}`);
}
console.log('PASS CP6 theme: system/legacy font loading and proposed text/button contrast >= 4.5:1');
