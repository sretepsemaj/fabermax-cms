import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from '@astrojs/compiler';

const project = fileURLToPath(new URL('../../../', import.meta.url));
const front = join(project, 'frontend');
const src = join(front, 'src');
const admin = join(src, 'admin');
const groups = ['home', 'site-profile', 'site-settings', 'media', 'pages', 'header', 'footer', 'publish', 'site-list', 'orion', 'i18n'];
const screens = {
  index: 'home', auth: 'home', signup: 'home', sites: 'site-list', pages: 'pages', 'pages/[id]': 'pages',
  preview: 'pages', headerNav: 'header', footer: 'footer', site: 'site-settings', 'site-profile': 'site-profile',
  export: 'publish', 'media/images/index': 'media', 'media/images/edit': 'media',
};

test('DES-ORG-3: tile folders own the screens and keep lower-case directory names', () => {
  assert.deepEqual(readdirSync(admin, { withFileTypes: true }).filter(e => e.isDirectory()).map(e => e.name).sort(), [...groups].sort());
  for (const base of [admin, join(src, 'site')]) {
    for (const e of readdirSync(base, { recursive: true, withFileTypes: true })) {
      assert.ok(!e.isSymbolicLink(), e.name);
      if (e.isDirectory()) assert.match(e.name, /^[a-z0-9]+(?:-[a-z0-9]+)*$/);
    }
  }
  for (const owner of ['header/admin/menu/components/MenuCard.astro', 'publish/domain/admin/components/DomainCard.astro', 'site-list/admin/components/DemoLinkForm.astro']) {
    assert.ok(existsSync(join(admin, owner)), owner);
  }
});

test('DES-ORG-1: admin screen routes delegate to the owning group', async () => {
  const routes = join(src, 'pages/admin');
  for (const file of readdirSync(routes, { recursive: true }).filter(file => file.endsWith('.astro'))) {
    const path = join(routes, file);
    const { ast } = await parse(readFileSync(path, 'utf8'));
    const nodes = ast.children.filter(n => n.type !== 'text' || n.value.trim());
    const code = nodes.find(n => n.type === 'frontmatter').value;
    if (file === 'media/index.astro') {
      assert.match(code, /return Astro\.redirect\('\/admin\/media\/images', 302\)/);
      continue;
    }
    const group = screens[file.slice(0, -'.astro'.length)];
    assert.ok(group, `Map the screen for ${file}`);
    const component = nodes.filter(n => n.type !== 'frontmatter');
    assert.equal(component.length, 1, file);
    assert.equal(component[0].type, 'component', file);
    const spec = code.match(new RegExp(`import ${component[0].name} from ['"]([^'"]+)['"]`))?.[1];
    assert.ok(spec, file);
    const target = resolve(dirname(path), spec);
    assert.equal(relative(admin, target).split('/')[0], group);
    assert.ok(existsSync(target), target);
  }
  for (const route of Object.keys(screens)) assert.ok(existsSync(join(routes, route + '.astro')), route);
});

test('DES-ORG-1: maintained maps and callers use the current tree', () => {
  const old = 'features';
  for (const root of [src, join(front, 'tests')]) assert.ok(!existsSync(join(root, old)), root);
  const ignore = new Set(['node_modules', '.git', '.astro', 'dist', '__pycache__', '.pytest_cache', '.ruff_cache']);
  const obsolete = new RegExp(`\\b${old}[\\\\/]`);
  function audit(path) { assert.doesNotMatch(readFileSync(path, 'utf8'), obsolete, relative(project, path)); }
  function walk(root) {
    for (const e of readdirSync(root, { withFileTypes: true })) {
      const path = join(root, e.name);
      if (e.isDirectory()) {
        if (!ignore.has(e.name) && path !== join(project, 'backend/data')) walk(path);
      } else if (e.isFile() && /\.(?:astro|[cm]?[jt]sx?|css|scss|json|md|txt|py|toml|ya?ml|sh|html|svg)$/.test(e.name)) audit(path);
    }
  }
  walk(front); walk(join(project, 'backend'));
  audit(join(project, 'README.md')); audit(join(project, 'architecture.md'));
});
