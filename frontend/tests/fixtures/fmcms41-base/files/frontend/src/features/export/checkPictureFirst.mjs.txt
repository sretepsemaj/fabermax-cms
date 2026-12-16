import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { format } from 'node:util';
import { createServer } from 'vite';

// Stdout is exclusively the protocol. All tooling diagnostics go to stderr.
console.log = console.info = console.warn = console.error = (...args) => process.stderr.write(format(...args) + '\n');
const deadline = setTimeout(() => { console.error('Picture First checker timed out'); process.exit(1); }, 25000);
let server, cache;
try {
  const includeHtml = process.argv.length === 4 && process.argv[3] === '--include-html';
  if (process.argv.length !== 3 && !includeHtml) throw Error('Usage: checkPictureFirst.mjs <snapshot-directory> [--include-html]');
  const directory = resolve(process.argv[2]);
  const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
  const read = name => JSON.parse(readFileSync(join(directory, name + '.json'), 'utf8'));
  const site = read('site'), pages = read('pages'), media = read('media'), manifest = read('manifest');
  if (!object(site) || !object(site.site_config) || !object(site.site_config.identity) ||
      !object(pages) || !Array.isArray(pages.items) || !object(media) || !Array.isArray(media.items) ||
      !object(manifest) || !object(manifest.settings)) throw Error('Malformed export snapshot envelope');
  if (pages.items.some(page => !object(page) || typeof page.path !== 'string' || !page.path.startsWith('/') ||
      typeof page.published !== 'boolean' || typeof page.template !== 'string') || media.items.some(item => !object(item))) {
    throw Error('Malformed export snapshot records');
  }
  const base = process.env.CMS_EXPORT_BASE_PATH || manifest.settings.base_path;
  const origin = process.env.CMS_EXPORT_SITE_URL || manifest.settings.public_site_url;
  if (typeof base !== 'string' || !base.startsWith('/') || base.startsWith('//') || /[\\%?#:\s]/.test(base) ||
      base.split('/').some(part => part === '.' || part === '..')) throw Error('Invalid export base path');
  const url = new URL(origin);
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.pathname !== '/' || url.search || url.hash) throw Error('Invalid export site origin');
  process.env.CMS_EXPORT_SNAPSHOT_DIR = directory;
  process.env.CMS_EXPORT_BASE_PATH = base;
  process.env.CMS_EXPORT_SITE_URL = origin;
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
  cache = mkdtempSync(join(tmpdir(), 'picture-first-check-'));
  server = await createServer({ root, base, configFile: false, envFile: false, cacheDir: cache,
    logLevel: 'error', server: { middlewareMode: true, watch: null, ws: false, hmr: false } });
  const { checkPictureFirstSnapshot } = await server.ssrLoadModule(resolve(root, 'src/features/export/pictureFirst.ts'));
  const routes = includeHtml ? {} : undefined;
  const issues = await checkPictureFirstSnapshot(routes);
  await server.close(); server = undefined;
  process.stdout.write(JSON.stringify(includeHtml ? { issues, routes } : { issues }) + '\n');
} catch (error) {
  console.error(error);
  process.exitCode = 1;
} finally {
  if (server) await server.close();
  if (cache) rmSync(cache, { recursive: true, force: true });
  clearTimeout(deadline);
}
