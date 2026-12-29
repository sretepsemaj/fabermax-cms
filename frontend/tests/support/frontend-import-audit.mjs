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

function cssImports(text) {
  const specs = [];
  walkCss(parseCss(text), node => {
    if (node.type === 'Atrule' && node.name.toLowerCase() === 'import') {
      const path = node.prelude?.children.first;
      if (path?.type === 'String') {
        // A quoted sibling stylesheet need not start with './'. Bare imports
        // such as tailwindcss/utilities are package entry points, not src files.
        specs.push(/^[^/:]+\.css$/.test(path.value) ? './' + path.value : path.value);
      }
    } else if (node.type === 'Url' && !/^(?:[\w+-]+:|#|\/\/)/.test(node.value)) {
      specs.push(/^[./]/.test(node.value) ? node.value : './' + node.value);
    }
  });
  return specs;
}

async function dependencies(path, text) {
  if (path.endsWith('.css')) return cssImports(text);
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
      } else specs.push(...cssImports(body));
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
  // These external callers are not TS imports. builder.py stages routes that import
  // routes.ts and pictureFirst.ts (including 404); picture_first.py runs the Node CLI.
  const exportService = resolve(frontendRoot, '../backend/app/services/export');
  const external = [
    ['builder.py', 'src/features/export/routes.ts'],
    ['picture_first.py', 'src/features/export/checkPictureFirst.mjs'],
  ];
  const unresolved = new Set();
  for (const [caller, entry] of external) {
    if (!regular(join(exportService, caller))) continue;
    if (files.includes(entry)) roots.push(entry);
    else unresolved.add(`backend/app/services/export/${caller}: ${entry}`);
  }
  const configs = ['astro.config.mjs'].filter(path => regular(join(frontendRoot, path)));
  roots.push(...configs);
  // The portable template registry and stylesheet checker are also exercised by
  // package-contract tests. Follow actual test imports, not mentions or entire folders.
  const testsDir = join(frontendRoot, 'tests');
  const tests = existsSync(testsDir) ? walk(testsDir) : [];
  roots.push(...tests.filter(path => /\.test\.(ts|mjs|js)$/.test(path)));
  const graph = new Map();
  for (const path of [...files.filter(moduleFile), ...configs, ...tests]) {
    const edges = [];
    for (const spec of await dependencies(path, readFileSync(join(frontendRoot, path), 'utf8'))) {
      if (!spec.startsWith('.') && !spec.startsWith('/src/')) continue;
      const clean = spec.split(/[?#]/, 1)[0];
      const base = resolve(frontendRoot, clean.startsWith('/') ? clean.slice(1) : join(dirname(path), clean));
      const found = [base, ...extensions.map(ext => base + ext), ...extensions.map(ext => join(base, 'index' + ext))].find(regular);
      if (found) edges.push(local(found));
      else unresolved.add(`${path}: ${spec}`);
    }
    graph.set(path, edges);
  }
  const live = new Set();
  for (const path of roots) {
    if (live.has(path)) continue;
    live.add(path);
    roots.push(...(graph.get(path) ?? []));
  }
  return { files, unimported: files.filter(path => !live.has(path)), unresolved: [...unresolved].sort() };
}
