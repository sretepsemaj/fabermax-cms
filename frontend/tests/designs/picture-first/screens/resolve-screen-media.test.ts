import { test } from 'node:test';
import assert from 'node:assert/strict';
import { resolveScreenMedia } from '../../../../src/designs/picture-first/screens/resolve-screen-media.ts';
import { SCREENS, screensCss } from '../../../../src/designs/picture-first/screens/screens.ts';

test('DES-TPL-1: named screens resolve in order and nesting from the shared registry', () => {
  for (const screen of SCREENS) {
    assert.equal(resolveScreenMedia(`@supports (display: grid) { @media ( --${screen.name} ) { a { display: grid; } } }`), `@supports (display: grid) { @media ${screen.query ?? 'all'} { a { display: grid; } } }`);
  }
  const resolved = resolveScreenMedia(screensCss());
  assert.doesNotMatch(resolved, /@custom-media/);
  for (const s of SCREENS) {
    assert.ok(resolved.includes(`--side: ${s.sideMarginPx}px`));
    if (s.query) assert.ok(resolved.includes(s.query));
  }
});

test('DES-TPL-1: resolver preserves balanced custom-property values but resolves nested media rules', () => {
  for (const name of ['tablet', 'unknown']) {
    const payload = `--payload: { @media (--${name}) { --nested: [foo({ a: b; })]; } };`;
    const input = `.x { ${payload} @media (--laptop) { color: inherit; } }`;
    const query = SCREENS.find(screen => screen.name === 'laptop')!.query;
    assert.equal(resolveScreenMedia(input), `.x { ${payload} @media ${query} { color: inherit; } }`);
    // A declaration can also end at its containing block without a semicolon.
    const unterminated = `.x { --payload: { @media (--${name}) {} } }`;
    assert.equal(resolveScreenMedia(unterminated), unterminated);
  }
});

test('DES-SID-1: compound named screen max-height resolves without changing other media', () => {
  const query = SCREENS.find(s => s.name === 'sideways')!.query;
  assert.equal(resolveScreenMedia('@media (--sideways) and (max-height: 500px) { a { color: red; } }'), `@media ${query} and (max-height: 500px) { a { color: red; } }`);
  assert.throws(() => resolveScreenMedia('@media (--sideways) and (max-width: 500px) {}'), /Compound/);
});

test('DES-TPL-1: resolver preserves lexical false positives and preference conditions', () => {
  const inert = `/* @media (--bogus) */
.x[data-note="@media (--laptop)"] { content: '@media (--tablet)'; --note: @media (--unknown); background: url(data:text/plain,@media(--unknown)); }
@media (prefers-color-scheme: dark) { a { color: inherit; } }
@media (prefers-reduced-motion: reduce) { a { transform: none; } }`;
  assert.equal(resolveScreenMedia(inert), inert);
  assert.throws(() => resolveScreenMedia('@media (--bogus) {}'), /bogus/);
  assert.throws(() => resolveScreenMedia('@media (--tablet) and (color) {}'), /Compound/);
  assert.throws(() => resolveScreenMedia('@media (--tablet), (--laptop) {}'), /Compound/);
});
