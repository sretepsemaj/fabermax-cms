import { spawnSync } from 'node:child_process';
import { cpSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';

export const front = fileURLToPath(new URL('../../', import.meta.url));
export const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const frozen = join(front, 'tests/fixtures/fmcms46-base');
export const provenance = JSON.parse(readFileSync(join(frozen, 'provenance.json')));

// A disposable SSR build with real middleware and route modules. An in-process adapter lets
// tests submit requests directly to the compiled routes without a live CMS.
export async function buildApp(root, prepareRoutes) {
  cpSync(join(front, 'src'), join(root, 'src'), { recursive: true });
  const pages = join(root, 'src/pages');
  for (const skip of ['admin/action', 'admin/demo.ts', '[collection]', 'index.astro', 'signup.astro', 'login.astro']) {
    rmSync(join(pages, skip), { force: true, recursive: true });
  }
  prepareRoutes?.(root, pages);
  writeFileSync(join(root, 'package.json'), '{"type":"module"}');
  writeFileSync(join(root, 'adapter.mjs'), `import { App } from 'astro/app'; export function createExports(manifest) { return { app: new App(manifest, false) }; }`);
  writeFileSync(join(root, 'astro.config.mjs'), `import tailwind from '@tailwindcss/vite';
    export default {output:'server',adapter:{name:'in-process',hooks:{'astro:config:done':({setAdapter})=>setAdapter({
      name:'in-process',serverEntrypoint:new URL('./adapter.mjs',import.meta.url).pathname,exports:['app'],supportedAstroFeatures:{serverOutput:'stable',staticOutput:'stable',hybridOutput:'stable'}})}},
      vite:{cacheDir:'./cache',plugins:[tailwind()]}};`);
  const cli = join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))), 'astro.js');
  const result = spawnSync(process.execPath, [cli, 'build'], { cwd: root, timeout: 90000, encoding: 'utf8',
    env: { ...process.env, ASTRO_TELEMETRY_DISABLED: '1', HOME: root, XDG_CACHE_HOME: join(root, 'cache') } });
  assert.equal(result.status, 0, result.stderr + result.stdout);
  return (await import(pathToFileURL(join(root, 'dist/server/entry.mjs')))).app;
}
