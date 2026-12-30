import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { parse } from '@astrojs/compiler';
import { parse as parseCss, walk as walkCss } from 'css-tree';
import ts from 'typescript';

const extensions = ['.ts', '.tsx', '.js', '.mjs', '.astro', '.css'];
const moduleFile = path => extensions.some(ext => path.endsWith(ext));
const regular = path => statSync(path, { throwIfNoEntry: false })?.isFile();

function scriptImports(text, path) {
  const specs = [];
  function visit(node) {
    const spec = ts.isImportDeclaration(node) || ts.isExportDeclaration(node) ? node.moduleSpecifier :
      ts.isCallExpression(node) && node.expression.kind === ts.SyntaxKind.ImportKeyword ? node.arguments[0] :
      ts.isImportTypeNode(node) && ts.isLiteralTypeNode(node.argument) ? node.argument.literal : undefined;
    if (spec && ts.isStringLiteralLike(spec)) specs.push(spec.text);
    ts.forEachChild(node, visit);
  }
  visit(ts.createSourceFile(path, text, ts.ScriptTarget.Latest, false, path.endsWith('.tsx') ? ts.ScriptKind.TSX : ts.ScriptKind.TS));
  return specs;
}

function cssImports(text, path, packages) {
  const specs = [];
  function add(url, isImport) {
    if (/^(?:[\w+-]+:|#|\/\/)/.test(url)) return;
    if (!/^[./]/.test(url)) {
      const pkg = url.split('/').slice(0, url.startsWith('@') ? 2 : 1).join('/');
      if (isImport && packages.has(pkg) && !regular(resolve(dirname(path), url.split(/[?#]/, 1)[0]))) return;
      url = './' + url;
    }
    specs.push(url);
  }
  walkCss(parseCss(text), function (node) {
    if (node.type === 'Atrule' && node.name.toLowerCase() === 'import') {
      const target = node.prelude?.children.first;
      if (target?.type === 'String' || target?.type === 'Url') add(target.value, true);
      return this.skip;
    }
    if (node.type === 'Url') add(node.value, false);
  });
  return specs;
}

async function dependencies(path, text, packages) {
  if (path.endsWith('.css')) return cssImports(text, path, packages);
  if (!path.endsWith('.astro')) return scriptImports(text, path);
  const specs = [];
  function visit(node) {
    if (node.type === 'frontmatter') specs.push(...scriptImports(node.value, path));
    if (node.type === 'element' && ['script', 'style'].includes(node.name)) {
      const body = node.children.map(child => child.value ?? '').join('');
      if (node.name === 'script') {
        const src = node.attributes.find(attr => attr.name === 'src' && attr.kind === 'quoted');
        if (src) specs.push(src.value);
        specs.push(...scriptImports(body, path));
      } else specs.push(...cssImports(body, path, packages));
    }
    node.children?.forEach(visit);
  }
  visit((await parse(text)).ast);
  return specs;
}

/** Import reachability, not inbound edge counts: orphan chains/cycles are dead too. */
export async function auditFrontendImports(frontendRoot) {
  const local = path => relative(frontendRoot, path).split(sep).join('/');
  const src = join(frontendRoot, 'src');
  function walk(dir, include = moduleFile) {
    return readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
      const path = join(dir, entry.name);
      return entry.isDirectory() ? (entry.name === 'node_modules' ? [] : walk(path, include)) : include(path) ? [local(path)] : [];
    });
  }
  const files = walk(src, path => moduleFile(path) || /\.(json|svg)$/.test(path)).sort();
  const configPath = join(frontendRoot, 'tsconfig.json');
  const ambient = new Set();
  if (existsSync(configPath)) {
    const config = ts.readConfigFile(configPath, ts.sys.readFile);
    for (const file of ts.parseJsonConfigFileContent(config.config, ts.sys, frontendRoot).fileNames) {
      if (file.endsWith('.d.ts')) ambient.add(local(file));
    }
  }
  const roots = files.filter(path => ambient.has(path) || /^src\/middleware\.(?:js|ts)$/.test(path) ||
    (path.startsWith('src/pages/') && /\.(astro|js|ts)$/.test(path) && !path.endsWith('.d.ts') && !path.split('/').some(part => part.startsWith('_'))));
  const manifest = join(frontendRoot, 'package.json');
  const pkg = regular(manifest) ? JSON.parse(readFileSync(manifest, 'utf8')) : {};
  const packages = new Set(Object.keys({ ...pkg.dependencies, ...pkg.devDependencies }));
  const service = 'backend/app/services/export';
  const { entries, pages } = existsSync(resolve(frontendRoot, '..', service))
    ? JSON.parse(execFileSync('python3', ['-I', '-B', fileURLToPath(new URL('./export-imports.py', import.meta.url)), frontendRoot],
      { encoding: 'utf8', timeout: 15000 })) : { entries: [], pages: {} };
  const unresolved = new Set();
  for (const entry of entries) {
    if (regular(resolve(frontendRoot, entry))) roots.push(local(resolve(frontendRoot, entry)));
    else unresolved.add(`${service}/picture_first.py: ${entry}`);
  }
  const configs = ['astro.config.mjs'].filter(path => regular(join(frontendRoot, path)));
  roots.push(...configs);
  // The portable template registry and stylesheet checker are also exercised by
  // package-contract tests. Follow actual test imports, not mentions or entire folders.
  const testsDir = join(frontendRoot, 'tests');
  const tests = existsSync(testsDir) ? walk(testsDir) : [];
  roots.push(...tests.filter(path => /\.test\.(ts|mjs|js)$/.test(path)));
  const graph = new Map();
  async function resolveEdges(path, text, importer = path) {
    const edges = [];
    for (const spec of await dependencies(join(frontendRoot, path), text, packages)) {
      if (!spec.startsWith('.') && !spec.startsWith('/src/')) continue;
      const clean = spec.split(/[?#]/, 1)[0];
      const base = resolve(frontendRoot, clean.startsWith('/') ? clean.slice(1) : join(dirname(path), clean));
      const found = [base, ...extensions.map(ext => base + ext), ...extensions.map(ext => join(base, 'index' + ext))].find(regular);
      if (found) edges.push(local(found));
      else unresolved.add(`${importer}: ${spec}`);
    }
    return edges;
  }
  for (const [path, text] of Object.entries(pages)) {
    roots.push(...await resolveEdges(path, text, `${service}/builder.py (${path})`));
  }
  for (const path of [...files.filter(moduleFile), ...configs, ...tests]) {
    graph.set(path, await resolveEdges(path, readFileSync(join(frontendRoot, path), 'utf8')));
  }
  const live = new Set();
  for (const path of roots) {
    if (live.has(path)) continue;
    live.add(path);
    roots.push(...(graph.get(path) ?? []));
  }
  return { files, unimported: files.filter(path => !live.has(path)), unresolved: [...unresolved].sort() };
}
