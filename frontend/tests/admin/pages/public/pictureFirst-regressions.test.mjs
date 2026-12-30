import test from 'node:test';
import assert from 'node:assert/strict';
import { astro, bounded, fixture, notFound, settle, start, until } from '../../../support/picture-first-copies.mjs';

function previewSuffixPicture(media) {
  const picture = media.find(item => item.media_type === 'image' && item.media_role === 'media_image' && item.collection && item.category && item.slug);
  assert.ok(picture);
  Object.assign(picture, { collection: 'collection', category: 'admin', slug: 'preview' });
  return '/collection/admin/preview';
}

test('R2-001 DES-ALL-1 real page loader enforces unpublished precedence without draft content', { timeout: 20000 }, async () => {
  const h = await start(true, true); const { state: s, site } = h;
  // These path components belong to the picture, not the admin router.
  const path = previewSuffixPicture(s.media);
  const copy = { html: '<html><body>Stale picture</body></html>', drawn_at: '2026-01-01T00:00:00Z' };
  const request = () => h.respond(astro(s.host, path), site, path);
  try {
    // The real API loader consumes the internal boundary. Its public projection
    // filters drafts exactly as list_public_pages_db does; only a boolean crosses.
    s.pages.push({ ...structuredClone(fixture.pages[0]), path, published: false, title: 'PRIVATE draft', content: { private: 'PRIVATE content' } });
    s.kept.set(s.host + '|' + path, copy);
    for (const failure of ['', 'media']) {
      s.failLoad = failure;
      for (const kind of ['page', 'throw', 'classic']) {
        s.kind = kind;
        const response = await request(); const html = await response.text();
        notFound(response, html); assert.doesNotMatch(html, /PRIVATE|Stale picture/);
        assert.equal(s.gets.length, 0, 'known unpublished address never reads its stale copy');
        assert.equal(s.puts.length, 0, 'colliding picture must not draw or save');
      }
    }
    const member = await h.respond(astro(s.host, path, { siteMember: true }), site, path);
    const memberHtml = await member.text(); notFound(member, memberHtml);
    assert.match(memberHtml, /fm-admin-bar/); assert.match(memberHtml, /href="\/admin"/);
    assert.doesNotMatch(memberHtml, /\/admin\/pages\//);
    assert.equal(s.gets.length, 0);
    assert.ok(s.pageGets.every(item => item.path === path && item.host === s.host));
    s.failLoad = 'pages';
    let response = await request(); assert.equal(response.status, 200);
    assert.equal(await response.text(), copy.html, 'unavailable address data is not proof of deletion');
    s.failLoad = ''; s.pages.pop(); s.kind = 'page';
    response = await request(); assert.equal(response.status, 200, 'picture is allowed when no draft reserves its address');
    await until(() => s.puts.length === 1, 'picture saved'); await settle();

    const before = s.pageGets.length;
    for (const a of [astro(s.host, '/admin/preview?id=1'), { ...astro(s.host), isPrerendered: true }]) {
      response = await h.respond(a); assert.equal(response.status, 200);
    }
    process.env.CMS_EXPORT_SNAPSHOT_DIR = '/controlled-snapshot';
    response = await h.respond(); assert.equal(response.status, 200);
    s.kind = 'throw';
    await assert.rejects(request(), error => error.issue?.location === path && error.issue.code === 'picture_first_page');
    delete process.env.CMS_EXPORT_SNAPSHOT_DIR;
    assert.equal(s.pageGets.length, before, 'preview/prerender/export never access the internal projection');
  } finally { await h.close(); }
});

test('R2-002 DES-ALL-1 reversed completion cannot leave a stale copy permanently deduplicated', { timeout: 20000 }, async () => {
  const h = await start(); const s = h.state;
  const a = '<html><body>Draw A</body></html>', b = '<html><body>Draw B</body></html>';
  try {
    s.holdPut = true; s.html = a;
    let response = await bounded(h.respond(), 'first response does not await save', 1000);
    assert.equal(await response.text(), a);
    await until(() => s.pending.length === 1, 'A write starts');
    s.html = b;
    response = await bounded(h.respond(), 'changed draw does not await A', 1000);
    assert.equal(await response.text(), b); await settle();
    // An adversarial backend completes the newest available request first. With
    // serialization B cannot even reach it until A has finished.
    assert.equal(s.puts.length, 1, 'B must be queued, not sent concurrently');
    s.pending.pop()();
    await until(() => s.puts.length === 2 && s.pending.length === 1, 'B starts after A commits');
    s.pending.pop()(); await settle();
    assert.deepEqual(s.commits, [a, b]);
    assert.equal(s.kept.get(s.host + '|/about').html, b);
    await h.respond(); await settle();
    assert.equal(s.kept.get(s.host + '|/about').html, b, 'subsequent B agrees with durable storage');
    assert.equal(s.puts.length, 2, 'only the actually committed hash is deduplicated');

    // Latest-draw coalescing must also handle returning to an in-flight hash.
    s.html = a; await h.respond();
    await until(() => s.pending.length === 1, 'next A starts');
    s.html = b; await h.respond(); s.html = a; await h.respond(); await settle();
    s.pending.pop()(); await settle();
    assert.equal(s.kept.get(s.host + '|/about').html, a);
    assert.equal(s.puts.length, 3, 'obsolete queued B is replaced by latest A');
  } finally { await h.close(); }
});
