// Focused shared-policy checks against the disposable, freshly installed frontend.
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { basename, dirname, join, resolve } from 'node:path';
import vm from 'node:vm';

const frontend = process.argv[2];
const require = createRequire(join(frontend, 'package.json'));
const ts = require('typescript');
const plain = (value) => JSON.parse(JSON.stringify(value));
// Public media items: the public API and the snapshot only hold published,
// non-deleted media, so the route policy does not see drafts or deleted items.
const artwork = {
  id: 1, file_key: 'artwork', media_type: 'image', media_role: 'media_image',
  collection: 'art', category: 'painting', slug: 'blue',
  title: 'Artwork', file_path: '/media/images/artwork.webp', is_featured: true,
};
const excluded = [
  ...['site_logo', 'home_image', 'content_image', 'contact_image'].map((media_role) => ({ ...artwork, media_role, title: media_role })),
  { ...artwork, media_type: 'video' },
  ...['collection', 'category', 'slug'].map((field) => ({ ...artwork, [field]: ' ' })),
  { ...artwork, collection: 'unfinished', category: 'sketches', slug: '' },
];
const pages = [
  { path: '/art', template: 'media', published: true },
  { path: '/sculpture', template: 'media', published: false },
  { path: '/work/sculpture', template: 'media', published: true },
];
const records = [...excluded, artwork, { ...artwork, id: 2, slug: 'red' }, artwork];

for (const base of ['/', '/portfolio', '/about', '/art']) {
  const cache = new Map();
  const env = { CMS_EXPORT_SNAPSHOT_DIR: '/synthetic' };
  const prefix = base === '/' ? '' : base;
  const requests = [];
  function load(file) {
    file = resolve(frontend, file);
    if (cache.has(file)) return cache.get(file);
    const exports = {};
    cache.set(file, exports);
    const source = readFileSync(file, 'utf8').replaceAll('import.meta.env.BASE_URL', JSON.stringify(base));
    const localRequire = (id) => {
      if (id === 'node:fs') return { readFileSync: (path) => {
        const data = basename(path) === 'media.json' ? records : pages;
        return JSON.stringify({ items: data });
      } };
      if (!id.startsWith('.')) return require(id);
      const modulePath = resolve(dirname(file), id);
      const target = existsSync(modulePath + '.ts') ? modulePath + '.ts' : join(modulePath, 'index.ts');
      if (target === join(frontend, 'src/lib/api.ts')) return { apiFetch: async (path) => {
        requests.push(path);
        assert.ok(['/public/v1/media', '/public/v1/media/featured'].includes(path));
        return { items: records };
      } };
      return load(target);
    };
    const result = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } });
    vm.runInNewContext(result.outputText, { exports, require: localRequire, process: { env } }, { filename: file });
    return exports;
  }

  const { artworkRoute, collectionPagePath } = load('src/features/media/core/publicRoutes.ts');
  const { imageMediaPublicHref } = load('src/features/media/images/core/paths.ts');
  const { mediaPublicHref } = load('src/features/media/core/mediaPaths.ts');
  const data = load('src/features/export/data.ts');
  const routes = load('src/features/export/routes.ts');
  const images = load('src/features/media/images/public/api.ts');
  for (const item of excluded) {
    assert.equal(artworkRoute(item), null);
    assert.equal(imageMediaPublicHref(item), null);
    assert.equal(images.mediaToImageMediaItem(item).canonical_path, null);
  }
  assert.deepEqual(plain(artworkRoute(artwork)), { collection: 'art', category: 'painting', slug: 'blue' });
  assert.equal(imageMediaPublicHref(artwork), prefix + '/art/painting/blue');
  assert.equal(imageMediaPublicHref({ ...artwork, slug: ' blue sky ' }), prefix + '/art/painting/blue%20sky');
  assert.equal(mediaPublicHref(artwork), prefix + '/art/painting/blue');
  assert.equal(collectionPagePath('art', pages), '/art');
  assert.equal(collectionPagePath('sculpture', pages), '/work/sculpture');
  assert.equal(collectionPagePath('photography', pages), '/');
  assert.equal(collectionPagePath('art', [{ path: '/art/', template: 'content', published: true }]), '/art');
  assert.equal(collectionPagePath('art', [{ path: '/art', template: 'media', published: false }]), '/');
  assert.equal(data.getExportMedia().length, records.length, 'route selection must not filter the asset snapshot');
  assert.deepEqual(plain(routes.getExportMediaCategoryStaticPaths()), [{ params: { collection: 'art', category: 'painting' } }]);
  assert.deepEqual(plain(routes.getExportMediaDetailStaticPaths()), [
    { params: { collection: 'art', category: 'painting', slug: 'blue' } },
    { params: { collection: 'art', category: 'painting', slug: 'red' } },
  ]);
  // Detail lookup must not choose the first (incidental) record with this tuple.
  for (const mode of ['snapshot', 'server']) {
    if (mode === 'server') delete env.CMS_EXPORT_SNAPSHOT_DIR;
    const image = await images.getImageByPath({ collection: 'art', category: 'painting', slug: 'blue' });
    assert.equal(image.title, 'Artwork');
    assert.equal(image.canonical_path, '/art/painting/blue');
    assert.ok((await images.getFeaturedImages()).every((item) => item.title === 'Artwork'));
    await assert.rejects(images.getImageByPath({ collection: 'branding', category: 'logos', slug: 'logo' }), /Image not found/);
  }
  assert.ok(requests.length > 0, 'server-mode adapter exercised with synthetic API responses');
  assert.deepEqual(plain(routes.getExportMediaCategoryStaticPaths()), []);
  assert.deepEqual(plain(routes.getExportMediaDetailStaticPaths()), []);
}
console.log('PASS CP3 shared policy: eligibility, deduplication, retained snapshot media, URL encoding/base collisions, nested/missing gallery navigation, snapshot/server detail selection');
