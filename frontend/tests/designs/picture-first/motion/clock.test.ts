import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFile } from 'node:fs/promises';
import { clockFrame, clockScript } from '../../../../src/designs/picture-first/motion/clock.ts';
import { sampleCurve, PICTURE_FIRST_CURVE } from '../../../../src/designs/picture-first/motion/curve.ts';
import { forEachScreen, bounded } from '../screens/screen-helper.ts';
import { pictureFirst } from '../../../../src/designs/picture-first/skin/index.ts';
import { screensCss } from '../../../../src/designs/picture-first/screens/screens.ts';
import { resolveScreenMedia } from '../../../../src/designs/picture-first/screens/resolve-screen-media.ts';

const times = [-16001, -1, 0, 319, 320, 1120, 1920, 3200, 5280, 6240, 6560, 7600, 7999, 8000, 8320, 12000, 12000, 20000, 64000, 4000];
test('DES-SCR-1 DES-SCR-1: wall-clock samples, boundaries, repeats, skipped slots and backward jumps', () => {
  const mod = (a: number, b: number) => ((a % b) + b) % b;
  for (const now of times) for (const count of [1, 3, 7]) {
    const progress = mod(now, 8000) / 8000;
    assert.deepEqual(clockFrame(now, count), { index: mod(Math.floor(now / 8000), count), progress, ...sampleCurve(PICTURE_FIRST_CURVE, progress) });
    assert.deepEqual(clockFrame(now, count, true), { index: 0, progress: 0, pic: 1, words: 1 });
  }
  for (const now of [NaN, Infinity, -Infinity]) assert.throws(() => clockFrame(now, 3), RangeError);
  for (const count of [0, -1, 1.1, NaN, Infinity]) assert.throws(() => clockFrame(0, count), RangeError);
  assert.ok(Buffer.byteLength(clockScript()) < 4000);
  assert.equal(clockScript(), clockScript());
});

// Instrument setters synchronously, including dot toggles, rather than observing final DOM.
const harness = `
window.now=12000;window.queue=new Map();let serial=0;window.mutations=[];
Date.now=()=>window.now;
requestAnimationFrame=cb=>{queue.set(++serial,cb);return serial};
cancelAnimationFrame=id=>queue.delete(id);
window.step=t=>{window.now=t;const callbacks=[...queue.values()];queue.clear();callbacks.forEach(cb=>cb(17));};
const record=()=>{const s=document.querySelector('.h-stage');mutations.push([matchMedia('(prefers-reduced-motion: reduce)').matches,...['--pic','--words'].map(k=>Number(s.style.getPropertyValue(k)))]);};
for(const key of ['src','alt']){const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,key);Object.defineProperty(HTMLImageElement.prototype,key,{...d,set(v){record();d.set.call(this,v)}});}
const d=Object.getOwnPropertyDescriptor(Node.prototype,'textContent');Object.defineProperty(Node.prototype,'textContent',{...d,set(v){if(this.matches?.('.g-eyebrow,h2'))record();d.set.call(this,v)}});
const toggle=DOMTokenList.prototype.toggle;DOMTokenList.prototype.toggle=function(...args){record();return toggle.apply(this,args)};
`;
const snapshot = `(()=>{const s=document.querySelector('.h-stage');return {
 title:s?.querySelector('h2')?.textContent,alt:s?.querySelector('img')?.alt,
 category:s?.querySelector('.g-eyebrow')?.textContent,
 dots:[...(s?.querySelectorAll('.h-dots i')||[])].map(n=>n.classList.contains('on')),
 parts:['.g-photo','.g-words'].map(k=>{const c=getComputedStyle(document.querySelector(k));return [Number(c.opacity),c.transform]}),
 variables:['--pic','--words'].map(k=>s?.style.getPropertyValue(k)),pending:window.queue?.size||0,mutations:window.mutations||[]};})()`;

test('DES-SCR-1 DES-SCR-1 DES-SCR-1: Home fixture across all screens, hidden swaps, preferences and fail-open', async () => {
  const fixture = await readFile(new URL('./clock-fixture.html', import.meta.url), 'utf8');
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Home);
  const html = (body = fixture, script = '') => `<style>${css}</style>${body}${script ? `<script>${script}</script>` : ''}`;
  const url = (body: string) => 'data:text/html;charset=utf-8,' + encodeURIComponent(body);
  await forEachScreen(url(html()), async (page, { size, motion }) => {
    const errors: string[] = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.context().route('**/*', route => { errors.push('External request'); return route.abort(); });
    const rest = (state: any, reduced: boolean) => {
      assert.equal(state.title, 'First title');
      for (const [opacity, transform] of state.parts) {
        assert.equal(opacity, 1);
        assert.ok(reduced ? transform === 'none' : ['none', 'matrix(1, 0, 0, 1, 0, 0)'].includes(transform));
      }
    };
    rest(await page.evaluate(snapshot), motion === 'reduce'); // omitted script
    const check = async (now: number, reduced: boolean) => {
      await page.evaluate(`step(${now})`);
      const state: any = await page.evaluate(snapshot), f = clockFrame(now, 3, reduced);
      const name = ['First', 'Second', 'Third'][f.index];
      assert.equal(state.title, name + ' title');assert.equal(state.alt, name);assert.equal(state.category, name + ' category');
      assert.deepEqual(state.dots, [0, 1, 2].map(i => i === f.index));
      assert.equal(state.pending, reduced ? 0 : 1);
      for (const [i, value] of [f.pic, f.words].entries()) assert.ok(Math.abs(state.parts[i][0] - value) < .0011);
      for (const [reduce, pic, words] of state.mutations) if (!reduce) assert.deepEqual([pic, words], [0, 0]);
      if (reduced) rest(state, true);
    };
    await page.addScriptTag({ content: harness });await page.addScriptTag({ content: clockScript() });
    for (const now of [12000, ...times]) await check(now, motion === 'reduce');
    for (const reduced of [false, true, false]) {
      await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
      await page.waitForFunction(`queue.size===${reduced ? 0 : 1}`, undefined, { polling: 25 });
      await check(20000, reduced);
    }
    // Different startup, same epoch.
    await page.goto(url(html()));await page.addScriptTag({ content: harness + 'now=0;' });await page.addScriptTag({ content: clockScript() });await check(20000, false);
    for (const bad of ['{', '[]', 'null', '[{"src":" "}]']) {
      await page.goto(url(html()));
      await page.locator('.h-stage').evaluate((s, bad) => s.setAttribute('data-slides', bad), bad);
      const before = await page.locator('.h-stage').innerHTML();
      await page.addScriptTag({ content: harness });await page.addScriptTag({ content: clockScript() });
      const state: any = await page.evaluate(snapshot);rest(state, false);assert.equal(state.pending, 0);assert.deepEqual(state.variables, ['', '']);
      assert.equal(await page.locator('.h-stage').innerHTML(), before);
    }
    for (const selector of ['.h-stage', 'img', '.g-eyebrow', 'h2']) {
      await page.goto(url(html()));await page.locator(selector).evaluate(n => n.remove());
      await page.addScriptTag({ content: harness });await page.addScriptTag({ content: clockScript() });
      assert.equal(await page.evaluate('queue.size'), 0);
    }
    // Loading-document path, and genuine disabled JavaScript with source present.
    await page.goto(url(html(fixture, 'Date.now=()=>12000;requestAnimationFrame=()=>1;' + clockScript())));
    assert.equal(await page.locator('h2').textContent(), 'Second title');
    const context = await bounded(page.context().browser()!.newContext({ javaScriptEnabled: false, viewport: size, reducedMotion: motion }), 'disabled clock context');
    try { const disabled = await bounded(context.newPage(), 'disabled clock page');await disabled.goto(url(html(fixture, clockScript())));rest(await disabled.evaluate(snapshot), motion === 'reduce'); }
    finally { await bounded(context.close(), 'disabled cleanup'); }
    assert.deepEqual(errors, []);
  });
});
