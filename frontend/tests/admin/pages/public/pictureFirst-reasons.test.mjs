import test from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:net';
import { start, astro, bounded } from '../../../support/picture-first-copies.mjs';
import { broken } from '../../../support/drawing-failures.mjs';

test('DES-ALL-2 DES-ALL-1: real public mapping logs cleaned structured fields once without changing kept responses', { timeout: 30000 }, async () => {
  // Reproduce parallel Vite workers: the default WebSocket port is already taken.
  const occupied = createServer();
  let h;
  const copy = { html: '<html><body>Kept visitor page</body></html>', drawn_at: '2026-04-05T06:07:08Z' };
  try {
    await bounded(new Promise((resolve, reject) => {
      occupied.once('error', error => error.code === 'EADDRINUSE' ? resolve() : reject(error));
      occupied.listen(24678, resolve);
    }), 'occupy default Vite WebSocket port');
    h = await start(false);
    assert.deepEqual(h.state.logs, [], 'SSR-only harness must not emit WebSocket port errors');
    const { data, page } = broken();
    h.state.pages = data.pages; h.state.media = data.media;
    h.state.kept.set(h.state.host + '|/about', copy);
    const site = { ...data.site, identity: { ...data.site.identity, page_design: 'picture_first' } };
    let response = await h.respond(astro(h.state.host), site);
    assert.equal(response.status, 200); assert.equal(response.headers.get('x-picture-first-copy'), copy.drawn_at); assert.equal(await response.text(), copy.html);
    assert.equal(h.state.logs.length, 1); assert.equal(h.state.gets.length, 1); assert.equal(h.state.puts.length, 0);
    const line = h.state.logs[0];
    assert.match(line, /site=.*mary\.localhost:3000/); assert.match(line, /path=\/about/);
    assert.match(line, /section=3\b/); assert.match(line, /section_id=hero\b/); assert.match(line, /reason=unsupported_section\b/);
    assert.match(line, /\/about: \/about section 3 \(hero\): unsupported type\/layout slot_section slot_section.hero/);
    h.state.logs.length = 0;
    page.content.sections[2].id = 'bad\nsection https://user:private@secret.test token=hidden-value';
    response = await h.respond(astro(h.state.host), site);
    assert.equal(await response.text(), copy.html); assert.equal(h.state.logs.length, 1);
    assert.doesNotMatch(h.state.logs[0], /[\r\n]|private|hidden-value|secret\.test/);
    assert.match(h.state.logs[0], /section_id=bad section \[URL\] token=\[redacted\]/);
    assert.match(h.state.logs[0], /reason=unsupported_section/);
    assert.equal(h.state.puts.length, 0);
    h.state.logs.length = 0; h.state.failLoad = 'media';
    response = await h.respond(astro(h.state.host), site); assert.equal(await response.text(), copy.html);
    assert.equal(h.state.logs.length, 1); assert.match(h.state.logs[0], /media unavailable/); assert.doesNotMatch(h.state.logs[0], /section=|section_id=|reason=/);
  } finally {
    try { await h?.close(); }
    finally { if (occupied.listening) await bounded(new Promise((resolve, reject) => occupied.close(error => error ? reject(error) : resolve())), 'release WebSocket port'); }
  }
});
