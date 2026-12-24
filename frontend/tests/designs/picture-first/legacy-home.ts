// Compare historical default/partial Home documents without refreshing any digest.
// Translate only the three changed footer CSS fragments and the measured row plus
// full footer. All page links (including routed hrefs), stage, header, metadata,
// other styles and serialized scripts still participate in the byte comparison.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolveScreenMedia } from '../../../src/designs/picture-first/screens/resolve-screen-media.ts';
import { rowSpace, rowSpaceTablet, afterHome } from '../../../src/designs/picture-first/parts/footer/styles.ts';

const frozen = readFileSync(new URL('../../fixtures/fmcms52-base/parts/footer/styles.ts.txt', import.meta.url), 'utf8');
const fragments = [rowSpace, rowSpaceTablet, afterHome].map((now, i) => {
  const name = ['homeFooter', 'homeFooterTablet', 'homeFooterSideways'][i];
  const old = frozen.match(new RegExp('export const ' + name + ' = `([^`]+)`;'))![1];
  return [resolveScreenMedia(now), resolveScreenMedia(old)];
});

export function legacyDefaultHome(html: string): string {
  for (const [now, old] of fragments) {
    assert.ok(html.includes(now), 'Missing Home layout fragment');
    html = html.replace(now, old);
  }
  const row = /<div class="s-nav h-row-space" inert aria-hidden="true">((?:<span>[^<]*<\/span>)*)<\/div><\/div><footer class="s-foot">(?:<a class="s-name" href="[^"]*">[^<]*<\/a>)?<nav aria-label="Pages">((?:<a href="[^"]*">[^<]*<\/a>)*)<\/nav>(?:<p>[^<]*<\/p>)?<\/footer>/;
  const m = row.exec(html);
  assert.ok(m, 'Expected one full default footer following the Home presentation');
  assert.equal(m[1], m[2].replace(/<a href="[^"]*">/g, '<span>').replaceAll('</a>', '</span>'));
  return html.replace(row, () => `<nav class="h-foot" aria-label="Pages">${m[2]}</nav></div>`);
}
