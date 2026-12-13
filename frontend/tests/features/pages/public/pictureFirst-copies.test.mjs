import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { astro, bounded, fixture, notFound, root, settle, start, until } from '../../../support/picture-first-copies.mjs';

test('DES-ALL-1 public adapter persistence, recovery, absence and exempt callers', { timeout: 120000 }, async () => {
  const h = await start(); const { state: s, site } = h;
  const copy = { html: '<!doctype html><html><body><main>Kept good Picture First</main></body></html>', drawn_at: '2026-01-02T03:04:05Z' };
  try {
    const fresh = s.html;
    let response = await h.respond(); assert.ok(response); assert.equal(response.status, 200); assert.equal(await response.text(), fresh);
    await until(() => s.puts.length === 1, 'successful draw must save a copy'); await settle();
    assert.equal(s.puts[0].html, fresh); assert.equal(s.puts[0].path, '/about');
    assert.equal(response.headers.get('x-picture-first-copy'), null);
    for (let i = 0; i < 3; i++) { response = await h.respond(); assert.equal(await response.text(), fresh); }
    await h.respond(astro(s.host), site, '/about/');
    await settle(); assert.equal(s.puts.length, 1, 'same site/normalized path/hash is stored once');
    s.html = fresh.replace('Fresh controlled', 'Changed controlled');
    response = await h.respond(); assert.equal(await response.text(), s.html);
    await until(() => s.puts.length === 2, 'changed HTML is saved'); await settle();
    const picture = fixture.media.find(item => item.media_type === 'image' && item.media_role === 'media_image' && item.collection && item.category && item.slug && item.width > 0 && item.height > 0);
    assert.ok(picture); const picturePath = `/${picture.collection}/${picture.category}/${picture.slug}`;
    response = await h.respond(astro(s.host, picturePath), site, picturePath); assert.equal(response.status, 200);
    await until(() => s.puts.length === 3, 'picture page is independently saved'); await settle();
    assert.equal(s.puts.at(-1).path, picturePath);
    s.host = 'other.localhost:3000';
    const other = { ...site, id: 9922, identity: { ...site.identity, site_name: 'Other site' } };
    response = await h.respond(astro(s.host), other); assert.equal(response.status, 200);
    await until(() => s.puts.length === 4, 'different tenant must not share process deduplication'); await settle();
    s.host = 'mary.localhost:3000';

    s.html = fresh.replace('Fresh controlled', 'Nonblocking'); s.holdPut = true;
    response = await bounded(h.respond(), 'a pending store must not delay visitors', 1000);
    assert.equal(response.status, 200); assert.equal(await response.text(), s.html);
    await until(() => s.pending.length > 0, 'pending store started');
    for (const release of s.pending.splice(0)) release(); s.holdPut = false; await settle();
    s.html = fresh.replace('Fresh controlled', 'Failed-store'); s.putFailure = true;
    const prior = s.puts.length;
    response = await h.respond(); assert.equal(response.status, 200); assert.equal(await response.text(), s.html);
    await until(() => s.puts.length > prior, 'failed store attempted'); await settle();
    assert.ok(s.logs.some(line => /copy store unavailable/.test(line)), 'store failures are logged');
    s.putFailure = false;
    const failedCount = s.puts.length;
    await h.respond(); await until(() => s.puts.length > failedCount, 'failed stores are retryable'); await settle();

    s.html = fresh.replace('Fresh controlled', 'Member fresh');
    const memberPuts = s.puts.length;
    response = await h.respond(astro(s.host, '/about', { siteMember: true }));
    assert.match(await response.text(), /fm-admin-bar/);
    await until(() => s.puts.length > memberPuts, 'member draw saved'); await settle();
    assert.doesNotMatch(s.puts.at(-1).html, /fm-admin-bar/);
    s.html = fresh.replace('Fresh controlled', 'Synchronous failure'); s.syncPutFailure = true;
    response = await h.respond(); assert.equal(response.status, 200); await settle();
    assert.ok(s.logs.some(line => line.includes('synchronous store failure')));
    s.syncPutFailure = false;
    const syncPuts = s.puts.length;
    await h.respond(); await until(() => s.puts.length > syncPuts, 'synchronous store retry'); await settle();

    s.kept.set(s.host + '|/about', copy);
    for (const kind of ['throw', 'classic']) {
      s.kind = kind; s.logs.length = 0;
      response = await h.respond(); assert.ok(response, 'failure must not return null');
      assert.equal(response.status, 200); assert.equal(await response.text(), copy.html);
      assert.equal(response.headers.get('content-type'), 'text/html; charset=utf-8');
      assert.equal(response.headers.get('x-picture-first-copy'), copy.drawn_at);
      const failure = kind === 'throw' ? 'draw exploded' : 'unsupported mapped section';
      const lines = s.logs.filter(line => line.includes(failure)); assert.equal(lines.length, 1);
      assert.match(lines[0], /\/about/); assert.ok(lines[0].includes(s.host) || lines[0].includes(site.identity.site_name) || /site[^\n]*\b1\b/i.test(lines[0]), 'log identifies the site');
      assert.doesNotMatch(lines[0], /[\r\n]/, 'failure log is one line');
    }
    s.kind = 'page';
    for (const load of ['pages', 'media']) {
      s.failLoad = load;
      response = await h.respond(); assert.ok(response); assert.equal(response.status, 200);
      assert.equal(await response.text(), copy.html); assert.equal(response.headers.get('x-picture-first-copy'), copy.drawn_at);
    }
    s.failLoad = ''; s.kind = 'throw';
    const beforeMember = s.puts.length;
    response = await h.respond(astro(s.host, '/about', { siteMember: true }));
    const member = await response.text(); assert.equal(response.status, 200); assert.match(member, /fm-admin-bar/); assert.match(member, /Kept good Picture First/);
    assert.equal(response.headers.get('x-picture-first-copy'), copy.drawn_at); await settle(); assert.equal(s.puts.length, beforeMember);
    s.kept.clear();
    for (const kind of ['throw', 'classic']) {
      s.kind = kind; response = await h.respond(); assert.ok(response); notFound(response, await response.text());
      assert.equal(response.headers.get('x-picture-first-copy'), null);
    }
    s.getFailure = true; s.kind = 'throw';
    response = await h.respond(); notFound(response, await response.text());
    s.notFoundFailure = true;
    response = await h.respond(); notFound(response, await response.text(), false);
    s.notFoundFailure = false; s.getFailure = false;
    s.holdGet = true;
    response = await bounded(h.respond(), 'non-settling copy lookup is bounded', 2800);
    notFound(response, await response.text()); s.holdGet = false;
    response = await h.respond(astro(s.host, '/about', { siteMember: true }));
    const member404 = await response.text(); notFound(response, member404); assert.match(member404, /fm-admin-bar/);
    s.kind = 'not_found';
    for (const path of ['/never-existing-address', '/about']) {
      s.kept.set(s.host + '|' + path, copy);
      const reads = s.gets.length;
      response = await h.respond(astro(s.host, path), site, path); assert.ok(response); notFound(response, await response.text());
      assert.equal(s.gets.length, reads, 'not_found is never resurrected from a copy');
    }
    const about = s.pages.find(page => page.path === '/about'); assert.ok(about);
    about.published = false;
    s.failLoad = 'media'; s.kind = 'throw';
    let absenceReads = s.gets.length;
    response = await h.respond(); notFound(response, await response.text());
    assert.equal(s.gets.length, absenceReads, 'known unpublished outranks media failure');
    s.failLoad = '';
    const collision = { ...about, path: picturePath, published: false };
    s.pages.push(collision);
    absenceReads = s.gets.length;
    response = await h.respond(astro(s.host, picturePath), site, picturePath); notFound(response, await response.text());
    assert.equal(s.gets.length, absenceReads, 'unpublished page outranks colliding picture');
    s.pages.pop();
    let reads = s.gets.length; response = await h.respond(); assert.ok(response); notFound(response, await response.text()); assert.equal(s.gets.length, reads);
    s.pages = s.pages.filter(page => page.path !== '/about');
    reads = s.gets.length; response = await h.respond(); assert.ok(response); notFound(response, await response.text()); assert.equal(s.gets.length, reads);
    s.failLoad = 'media';
    response = await h.respond(); notFound(response, await response.text());
    assert.equal(s.gets.length, reads, 'missing non-picture address outranks unrelated media failure');
    // At an address that could be a picture, failed media loading proves nothing.
    s.kept.set(s.host + '|' + picturePath, copy);
    response = await h.respond(astro(s.host, picturePath), site, picturePath);
    assert.equal(response.status, 200); assert.equal(await response.text(), copy.html);
    s.failLoad = ''; s.pages = structuredClone(fixture.pages);

    s.kind = 'page';
    const noWork = () => [s.loads.length, s.puts.length, s.gets.length];
    for (const candidate of [null, { ...site, identity: {} }, ...['classic', 'unknown'].map(page_design => ({ ...site, identity: { ...site.identity, page_design } }))]) {
      const before = noWork(); assert.equal(await h.respond(astro(s.host), candidate), null); await settle(); assert.deepEqual(noWork(), before);
    }
    let before = noWork(); assert.equal(await h.respond(astro(s.host, '/about', { demoSignupUrl: '/signup' })), null); assert.deepEqual(noWork(), before);
    process.env.CMS_LOCAL_DEMO = 'true'; process.env.CMS_EXPORT_SNAPSHOT_DIR = '/controlled-snapshot';
    before = noWork(); assert.equal(await h.respond(), null); assert.deepEqual(noWork(), before);
    delete process.env.CMS_LOCAL_DEMO;
    let io = [s.puts.length, s.gets.length];
    response = await h.respond(); assert.ok(response); assert.equal(response.status, 200); await settle(); assert.deepEqual([s.puts.length, s.gets.length], io);
    for (const kind of ['throw', 'classic', 'not_found']) {
      s.kind = kind;
      await assert.rejects(h.respond(), error => {
        assert.equal(error.issue.code, 'picture_first_page'); assert.equal(error.issue.location, '/about'); return true;
      }, 'required visitor-export pages fail closed');
    }
    assert.deepEqual([s.puts.length, s.gets.length], io); delete process.env.CMS_EXPORT_SNAPSHOT_DIR;
    s.kind = 'page'; io = [s.puts.length, s.gets.length];
    response = await h.respond(astro(s.host, '/admin/preview/123', { siteMember: true })); assert.ok(response); assert.equal(response.status, 200);
    assert.doesNotMatch(await response.text(), /fm-admin-bar/); await settle(); assert.deepEqual([s.puts.length, s.gets.length], io);
    response = await h.respond({ ...astro(s.host), isPrerendered: true }); assert.ok(response); await settle(); assert.deepEqual([s.puts.length, s.gets.length], io);

    for (const route of ['index.astro', '[...path].astro', '[collection]/[category]/index.astro', '[collection]/[category]/[slug].astro']) {
      const source = readFileSync(root + '/src/pages/' + route, 'utf8');
      assert.match(source, /await pictureFirstResponse/); assert.match(source, /if \(pictureFirst\) return pictureFirst/);
    }
  } finally { await h.close(); }
});
