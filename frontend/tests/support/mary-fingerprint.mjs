import { execFileSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const support = import.meta.dirname;
const frontend = resolve(support, '../..');
export const goldenFor = name => join(frontend, 'tests/site/fixtures', name, 'drawn.json');
export const golden = goldenFor('mary');
export const serialize = value => JSON.stringify(value, null, 2) + '\n';

// @clause DES-ORG-5
export function drawFingerprint(name = 'mary') {
  const temp = mkdtempSync(join(tmpdir(), 'mary-drawing-'));
  try {
    const backend = join(temp, 'backend'), front = join(temp, 'frontend');
    for (const name of ['src', 'public/fonts', 'astro.config.mjs', 'package.json', 'tsconfig.json']) {
      cpSync(join(frontend, name), join(front, name), {recursive:true});
    }
    cpSync(resolve(frontend, '../backend/app'), join(backend, 'app'), {recursive:true});
    symlinkSync(dirname(dirname(fileURLToPath(import.meta.resolve('astro/package.json')))), join(temp,'node_modules'), 'dir');
    const env = {...process.env, TZ:'UTC', ASTRO_TELEMETRY_DISABLED:'1', HOME:join(temp,'home'),
      XDG_CACHE_HOME:join(temp,'cache'), VITE_CACHE_DIR:join(temp,'cache/vite'), PYTHONPATH:backend,
      DATA_DIR:join(temp,'data'), DATABASE_URL:'sqlite:///:memory:', DB_PATH:join(temp,'data/db'),
      PYTHONDONTWRITEBYTECODE:'1', NODE_OPTIONS:`--import=${pathToFileURL(join(support,'mary-calendar.mjs'))}`};
    for (const key of Object.keys(env)) if (key.startsWith('CMS_EXPORT_') || key === 'CMS_LOCAL_DEMO') delete env[key];
    mkdirSync(env.HOME);
    const fixture = dirname(goldenFor(name));
    for (const [cmd, script] of [[process.execPath,'mary-pages.mjs'], ['python','mary-export.py']]) {
      execFileSync(cmd, [join(support, script), temp, fixture], {cwd:front, env, timeout:180000, stdio:'inherit'});
    }
    const result = key => JSON.parse(readFileSync(join(temp, key+'.json'), 'utf8'));
    const {pages, coverageErrors} = result('pages');
    const {files, missing} = result('export');
    return {
      fingerprint: {version:1, pages, export:files},
      coverageErrors: [...coverageErrors, ...missing.map(file => `Required export file absent: ${file}`)],
    };
  } finally { rmSync(temp, {recursive:true, force:true}); }
}

if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  const name = process.argv[2] ?? 'mary';
  const {fingerprint, coverageErrors} = drawFingerprint(name);
  if (coverageErrors.length) throw new Error(coverageErrors.join('\n'));
  writeFileSync(goldenFor(name), serialize(fingerprint));
}
