const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const esbuild = require('esbuild');
const root = process.argv[2] || process.cwd();
const temp = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'media-size-'));
process.on('exit', () => fs.rmSync(temp, { recursive: true, force: true }));
const src = path.join(root, 'frontend/src');
const outfile = path.join(temp, 'media-bundle.cjs');
const normalize = path.join(src, 'features/media/core/normalize.ts');
const images = path.join(src, 'features/media/images/public/api.ts');
const exportsFile = path.join(src, 'features/export/data.ts');
esbuild.buildSync({
  stdin: { contents: `export { normalizeMediaPublicItem, normalizeMediaItem } from ${JSON.stringify(normalize)}; export { mediaToImageMediaItem } from ${JSON.stringify(images)}; export { getExportMedia } from ${JSON.stringify(exportsFile)};`, resolveDir: root, loader: 'ts' },
  outfile, bundle: true, platform: 'node', format: 'cjs', target: 'node22',
  define: { 'import.meta.env': '{}' }, nodePaths: ['/node_modules'], logLevel: 'warning'
});
const api = require(outfile);
const snapshot = path.join(temp, 'export-snapshot');
fs.mkdirSync(snapshot);
process.env.CMS_EXPORT_SNAPSHOT_DIR = snapshot;
for (const size of ['19 x 26 inches (image size)', '24" X 20"', '  24"  X 20"  ', null]) {
  const raw = { id: 1, file_key: 'picture', file_path: '/picture.webp', slug: 'picture', media_type: 'image', media_role: 'media_image', collection: 'gallery', category: 'giclees', size, price: '$ 4,600 - framed', materials: ['PASTEL'], description: 'Limited Edition of 65, Unframed' };
  assert.equal(api.normalizeMediaPublicItem(raw).size, size, 'Public normalization must preserve Size');
  assert.equal(api.normalizeMediaItem(raw).size, size, 'Admin normalization must preserve Size');
  const image = api.mediaToImageMediaItem(raw);
  assert.equal(image.size, size, 'Image API mapping must carry Size');
  assert.equal(image.price, raw.price);
  assert.deepEqual(image.materials, raw.materials);
  assert.equal(image.description, raw.description);
  fs.writeFileSync(path.join(snapshot, 'media.json'), JSON.stringify({ items: [raw] }));
  assert.equal(api.getExportMedia()[0].size, size, 'Export snapshot reader must preserve Size');
}
assert.equal(api.normalizeMediaPublicItem({}).size, null, 'Old snapshots without Size must still work');
assert.equal(api.normalizeMediaPublicItem({ size: '' }).size, null);
const library = fs.readFileSync(path.join(src, 'features/media/images/admin/components/edit/LibraryFields.astro'), 'utf8');
assert.match(library, /name\s*=\s*["']size["']/, 'Admin picture card needs a Size input');
assert.match(library, /item\.size/, 'Size input must read the stored value');
assert.match(library, /["']Size["']/, 'Size input needs a visible label');
const detail = fs.readFileSync(path.join(src, 'features/media/images/public/components/PieceDetail.astro'), 'utf8');
assert.match(detail, /item\.size/, 'Public detail component must consume Size');
for (const field of ['price', 'materials', 'description']) assert.ok(detail.includes('item.' + field), 'Public details must retain ' + field);
assert.match(detail, /item\.size\s*\?\s*<p[^>]*>\{item\.size\}<\/p>\s*:\s*null/);
const save = fs.readFileSync(path.join(src, 'pages/admin/action/media/save.ts'), 'utf8');
assert.match(save, /size: form\.has\('size'\) \? String\(form\.get\('size'\) \?\? ''\) : undefined/);
const admin = fs.readFileSync(path.join(src, 'features/media/admin/api.ts'), 'utf8');
assert.match(admin, /form\.append\('size', input\.size\)/);
console.log('Size normalization, mapping, export and conditional rendering/save wiring passed.');
