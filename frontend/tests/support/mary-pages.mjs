import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { createServer } from 'vite';

const [temp, fixture] = process.argv.slice(2), root = join(temp,'frontend');
// Mary's fixture predates saved header and footer settings; other sites keep their real ones in site.json.
const data = existsSync(join(fixture,'site.json')) ? JSON.parse(readFileSync(join(fixture,'site.json')))
  : {...JSON.parse(readFileSync(join(fixture,'cms-live.json'))), header:{}, footer:{show_site_name:true}};
const original = structuredClone(data);
globalThis.maryInput = data;
const boundaries = new Map([
  ['admin/pages/public/api','export const getCmsPages = async () => globalThis.maryInput.pages'],
  ['admin/media/public/api','export const getAllMedia = async () => globalThis.maryInput.media'],
  ['admin/header/public/api','export const getHeaderNavSettings = async () => globalThis.maryInput.header'],
  ['admin/footer/public/api','export const getFooterSettings = async () => globalThis.maryInput.footer'],
  ['lib/ssr',"export const getSsrApiBaseUrl = () => 'http://offline.invalid/api/'"],
  ['admin/pages/public/pictureFirstCopies','export const pictureFirstCopies = () => ({save(){}, async read(){return null}}); export const copyFailure = () => {}'],
].map(([path, body]) => [join(root,'src',path),body]));
const vite = await createServer({root, configFile:false, envFile:false, base:'/', cacheDir:join(temp,'live-cache'),
  server:{middlewareMode:true, watch:null, ws:false, hmr:false}, plugins:[{name:'mary-fixture', enforce:'pre',
    resolveId(id, importer) {
      if (!importer || !id.startsWith('.')) return;
      const path = resolve(dirname(importer),id).replace(/\.ts$/,'');
      if (boundaries.has(path)) return '\0'+path;
    }, load(id) { if (id.startsWith('\0')) return boundaries.get(id.slice(1)); },
  }]});
try {
  const {requiredPictureFirstPaths, drawPictureFirstExport} = await vite.ssrLoadModule('/src/admin/publish/pictureFirst.ts');
  const {pictureFirstResponse} = await vite.ssrLoadModule('/src/admin/pages/public/pictureFirst.ts');
  const paths = requiredPictureFirstPaths(data);
  const published = data.pages.filter(p => p.published), expected = new Set(published.map(p => p.path));
  const occupied = new Set(data.pages.map(p => p.path));
  const galleries = new Set();
  for (const m of data.media) {
    if (m.media_type !== 'image' || m.media_role !== 'media_image' || !m.collection || !m.category || !m.slug) continue;
    const gallery = `/${m.collection}/${m.category}`, path = gallery+'/'+m.slug;
    galleries.add(gallery);
    if (!occupied.has(path)) expected.add(path);
  }
  for (const p of published) {
    if (p.template === 'media' && galleries.has(p.path) && !occupied.has(p.path+'/all') &&
        !published.some(child => child.template === 'media' && child.nav_parent_id === p.id)) expected.add(p.path+'/all');
  }
  // Keep coverage failures separate from the inventory: a missing route must not
  // hide digest changes on other routes or prevent the static build from running.
  const enumerated = new Set(), coverageErrors = [];
  for (const path of paths) {
    if (enumerated.has(path)) coverageErrors.push(`Duplicate enumerated address: ${path}`);
    if (!expected.has(path)) coverageErrors.push(`Unexpected enumerated address: ${path}`);
    enumerated.add(path);
  }
  for (const path of expected) {
    if (!enumerated.has(path)) coverageErrors.push(`Required address not enumerated: ${path}`);
  }
  if (occupied.has('/404.html')) coverageErrors.push('Missing-address probe is occupied: /404.html');
  enumerated.add('/404.html');
  const pages = {};
  for (const path of [...enumerated].sort()) {
    const url = new URL(path, 'https://static.example');
    const response = await pictureFirstResponse({url, request:new Request(url), locals:{}, isPrerendered:false}, data.site, path);
    const expectedStatus = path === '/404.html' ? 404 : 200;
    if (response.status !== expectedStatus) coverageErrors.push(`Visitor status ${response.status} instead of ${expectedStatus}: ${path}`);
    const bytes = Buffer.from(await response.arrayBuffer());
    assert.doesNotMatch(bytes.toString(), /fm-admin-bar/);
    const exported = await drawPictureFirstExport(data,path,url.href);
    assert.equal(exported.status,response.status);
    assert.ok(bytes.equals(Buffer.from(exported.html)), 'export and visitor disagree: '+path);
    pages[path] = createHash('sha256').update(bytes).digest('hex');
  }
  assert.deepEqual(data,original);
  writeFileSync(join(temp,'pages.json'), JSON.stringify({pages, coverageErrors, requiredPaths:[...expected, '/404.html']}));
} finally { await vite.close(); }
