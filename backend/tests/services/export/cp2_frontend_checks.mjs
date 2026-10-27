// Run against a disposable frontend installed with npm ci; no browser/network tests.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import vm from 'node:vm';

const frontend = process.argv[2];
const ts = createRequire(join(frontend, 'package.json'))('typescript');
const read = (path) => readFileSync(join(frontend, path), 'utf8');
function evaluate(source, extra = {}) {
  const context = { exports: {}, ...extra };
  vm.runInNewContext(ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText, context);
  return context;
}
for (const base of ['/', '/portfolio', '/about', '/unrelated/project']) {
  const { exports: paths } = evaluate(read('src/lib/publicPath.ts').replace('import.meta.env.BASE_URL', JSON.stringify(base)));
  const prefix = base === '/' ? '' : base;
  for (const value of ['', 'https://other.test/a?b#c', 'http://other.test', '//cdn.test/a', 'mailto:a@b.test', 'tel:+123', 'data:image/png;base64,AA', 'custom+app:thing', '#part', '?q=1#part']) {
    assert.equal(paths.withBasePath(value), value);
    assert.equal(paths.fromSitePath(value), value);
  }
  for (const path of ['/', '/nested/page', '/nested/page?q=1#part', '/media/image.webp#view']) {
    const expected = `${prefix}${path}`;
    assert.equal(paths.fromSitePath(path), expected);
    assert.equal(paths.withBasePath(path), expected);
    assert.equal(paths.withBasePath(expected), expected);
    assert.equal(paths.withoutBasePath(expected), path);
  }
  assert.equal(paths.withBasePath('nested?q#f'), prefix + '/nested?q#f');
  assert.equal(paths.fromSitePath('nested?q#f'), prefix + '/nested?q#f');
  for (const suffix of ['', '/', '?from=cta#part', '#part']) {
    const sitePath = '/about/nested' + suffix;
    assert.equal(paths.fromSitePath(sitePath), prefix + sitePath);
    assert.equal(paths.withBasePath(paths.fromSitePath(sitePath)), prefix + sitePath);
    assert.equal(paths.withoutBasePath(paths.fromSitePath(sitePath)), sitePath);
    assert.equal(paths.fromSitePath(prefix + suffix), prefix + prefix + suffix);
  }
  if (prefix) {
    for (const suffix of ['', '?q=1', '#part', '?q=1#part']) {
      assert.equal(paths.withBasePath(prefix + suffix), prefix + suffix);
      assert.equal(paths.withoutBasePath(prefix + suffix), '/' + suffix);
    }
    assert.equal(paths.withBasePath(prefix + '-other?q#f'), prefix + prefix + '-other?q#f');
  }
  const { exports: images } = evaluate(read('src/features/media/images/core/paths.ts'), { require: () => paths });
  for (const value of ['//cdn.test/image', 'data:image/png;base64,AA', '?image', '#image']) assert.equal(images.resolveCmsImageSrc(value), value);
}

let apiCall;
const { exports: api } = evaluate(read('src/features/export/admin/api.ts'), {
  require: () => ({ apiFetch: async (...args) => { apiCall = args; return { run: { id: 'synthetic' } }; } }),
});
const settings = { public_site_url: ' https://unrelated.test/ ', base_path: ' /another ' };
await api.createAdminExportBuild(settings);
assert.equal(apiCall[0], '/admin/v1/export/build');
assert.equal(apiCall[1].method, 'POST');
assert.equal(apiCall[1].headers['Content-Type'], 'application/json');
assert.deepEqual(JSON.parse(apiCall[1].body), { public_site_url: 'https://unrelated.test/', base_path: '/another' });
assert.equal(JSON.parse(api.serializeExportBuildSettings({ ...settings, base_path: '' })).base_path, '/');

// Execute the active admin script with minimal DOM/fetch doubles, including its click handler.
const page = read('src/pages/admin/export.astro');
assert.match(page, /id="export-site-url"[^>]*required/);
assert.match(page, /id="export-base-path"/);
let click;
let request;
class HTMLElement {}
const button = new HTMLElement();
button.dataset = { exportAction: 'build' };
button.addEventListener = (_event, callback) => { click = callback; };
const fields = { 'export-site-url': { value: settings.public_site_url, reportValidity: () => true }, 'export-base-path': { value: settings.base_path } };
fields['export-action-status'] = { textContent: '' };
fields['export-deploy-status'] = { textContent: '' };
const adminClient = evaluate(page.split('<script>')[1].split('</script>')[0], {
  require: () => api, HTMLElement,
  document: { getElementById: (id) => fields[id], querySelectorAll: () => [button], querySelector: () => null },
  fetch: async (...args) => { request = args; return { ok: true }; },
  window: { location: { reload() {} } },
});
await click();
assert.equal(request[0], '/api/admin/v1/export/build');
assert.equal(request[1].body, apiCall[1].body);
request = undefined;
fields['export-site-url'].reportValidity = () => false;
await click();
assert.equal(request, undefined, 'missing origin must not submit a build');

// Renaming the UI must retain the publish API contract and report push results,
// not claim that GitHub Pages has finished deploying. All requests are doubles.
assert.match(page, /t\('admin.export.deploy.button', 'Export to GitHub'\)/);
assert.doesNotMatch(page, /Deploy Now|Deploying to GitHub Pages|Deploy finished/);
button.dataset.exportAction = 'publish';
for (const result of [
  { status: 'published', message: 'Export pushed to GitHub. Check GitHub Pages for deployment status.' },
  { status: 'unchanged', message: 'GitHub repository already matches the latest export. No new commit was pushed. Check GitHub Pages for deployment status.' },
  { status: 'blocked', message: 'Export not built yet' },
  { status: 'failed', message: 'Synthetic Git failure' },
]) {
  adminClient.fetch = async (...args) => {
    request = args;
    assert.equal(fields['export-deploy-status'].textContent, 'Exporting to GitHub...');
    return { ok: true, json: async () => ({ data: { result } }) };
  };
  await click();
  assert.equal(request[0], '/api/admin/v1/export/publish');
  assert.equal(request[1].method, 'POST');
  assert.equal(request[1].credentials, 'include');
  assert.equal(request[1].body, undefined, 'Export must not rebuild implicitly');
  assert.equal(fields['export-action-status'].textContent, result.message);
  assert.equal(fields['export-deploy-status'].textContent, result.message);
}

const configUrl = pathToFileURL(join(frontend, 'astro.config.mjs')).href;
const normal = (await import(configUrl + '?server')).default;
assert.equal(normal.output, 'server');
assert.equal(normal.site, undefined);
process.env.CMS_EXPORT_SNAPSHOT_DIR = '/synthetic';
await assert.rejects(import(configUrl + '?missing'), /CMS_EXPORT_SITE_URL is required/);
process.env.CMS_EXPORT_SITE_URL = 'https://unrelated.test';
process.env.CMS_EXPORT_BASE_PATH = '/another';
const exported = (await import(configUrl + '?export')).default;
assert.equal(exported.output, 'static');
assert.equal(exported.site, 'https://unrelated.test');
assert.equal(exported.base, '/another');
console.log('PASS: shared paths, image references, API and active UI serialization, Astro server/export configuration');
