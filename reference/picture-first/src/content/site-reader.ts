import { lstat, readFile, readdir } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import { loadLibrary } from '../media/library.ts';
import type { Library } from '../media/library.ts';
import { checkContent } from '../templates/template-contract.ts';
import type { TemplateDeclaration } from '../templates/template-contract.ts';

export interface Problem { file: string; field: string; message: string }
export interface Site { name: string; tagline: string; nav: { label: string; path: string }[] }
export interface Page { file: string; template: string; view: string | null; path: string; content: Record<string, unknown> }
export type SiteResult = { ok: true; site: Site; library: Library; pages: Page[] } | { ok: false; problems: Problem[] };
const object = (v: unknown): v is Record<string, unknown> => v !== null && typeof v === 'object' && !Array.isArray(v);
const text = (v: unknown): v is string => typeof v === 'string' && v.trim().length > 0;
const cleanPath = (v: unknown): v is string => typeof v === 'string' && (v === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(v) && !/[\s]/.test(v) && v.split('/').every(s => s !== '.' && s !== '..')));

/** @clause CNT-SRC-1 */
export async function loadSite(root: string, site: string, templates: readonly TemplateDeclaration[]): Promise<SiteResult> {
  const folder = resolve(root, 'sites', site);
  const problems: Problem[] = [];
  const add = (file: string, field: string, message: string) => { problems.push({ file, field, message }); };
  if (typeof site !== 'string' || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(site) || /\s/.test(site)) {
    return { ok: false, problems: [{ file: folder, field: 'site', message: 'Expected a lowercase hyphen-separated slug' }] };
  }
  // Deliberately no symlinks. Assumes no hostile concurrent replacement after lstat.
  const boundary = async (file: string, directory: boolean) => {
    try {
      const stat = await lstat(file);
      if (stat.isSymbolicLink() || !(directory ? stat.isDirectory() : stat.isFile())) {
        add(file, '$', `Expected a non-symlink ${directory ? 'directory' : 'regular file'}`); return false;
      }
      return true;
    } catch { add(file, '$', 'Missing or unreadable source'); return false; }
  };
  if (!await boundary(resolve(root, 'sites'), true) || !await boundary(folder, true)) return { ok: false, problems };
  const json = async (file: string) => {
    if (!await boundary(file, false)) return undefined;
    try {
      const value: unknown = JSON.parse(await readFile(file, 'utf8'));
      if (object(value)) return value;
      add(file, '$', 'Expected an object');
    } catch { add(file, '$', 'Unreadable file or invalid JSON'); }
    return undefined;
  };
  const siteFile = join(folder, 'site.json');
  const data = await json(siteFile);
  if (data) {
    for (const key of ['name', 'tagline']) if (!text(data[key])) add(siteFile, key, 'Expected nonblank text');
    if (!Array.isArray(data.nav) || ![3, 4].includes(data.nav.length)) add(siteFile, 'nav', 'Expected three or four navigation links');
    if (Array.isArray(data.nav)) data.nav.forEach((nav, i) => {
      if (!object(nav)) { add(siteFile, `nav[${i}]`, 'Expected an object'); return; }
      if (!text(nav.label)) add(siteFile, `nav[${i}].label`, 'Expected nonblank text');
      if (!cleanPath(nav.path)) add(siteFile, `nav[${i}].path`, 'Expected a clean site path');
    });
  }
  const libraryFile = join(folder, 'library.json');
  let library: Library | undefined;
  if (await boundary(libraryFile, false)) {
    try {
      const result = await loadLibrary(root, site);
      if (result.ok) library = result.library;
      else for (const problem of result.problems) {
        const split = problem.indexOf(':');
        const field = problem.slice(0, split);
        add(libraryFile, field === 'library' || split < 0 ? '$' : field, problem);
      }
    } catch { add(libraryFile, '$', 'Unreadable library file'); }
  }
  const pages: Page[] = [];
  const paths = new Map<string, string[]>();
  const pagesDir = join(folder, 'pages');
  if (await boundary(pagesDir, true)) {
    let names: string[] = [];
    try { names = (await readdir(pagesDir)).filter(name => name.endsWith('.json')).sort(); }
    catch { add(pagesDir, '$', 'Unreadable pages directory'); }
    for (const name of names) {
      const file = join(pagesDir, name);
      const page = await json(file);
      if (!page) continue;
      const before = problems.length;
      const named = templates.filter(t => t.name === page.template);
      const view = page.view === undefined ? null : page.view;
      const declaration = named.find(t => t.view === view);
      if (!named.length) add(file, 'template', 'Template is not supplied');
      else if (!declaration) add(file, 'view', 'View does not match a supplied declaration');
      if (!object(page.content)) add(file, 'content', 'Expected an object');
      if (!cleanPath(page.path)) add(file, 'path', 'Expected a clean site path');
      else paths.set(page.path, [...(paths.get(page.path) ?? []), file]);
      if (problems.length === before) pages.push({ file, template: page.template as string, view: view as string | null, path: page.path as string, content: page.content as Record<string, unknown> });
    }
  }
  for (const files of paths.values()) if (files.length > 1) for (const file of files) add(file, 'path', 'Duplicate page path');
  if (problems.length || !library || !data) return { ok: false, problems };
  return { ok: true, site: { name: data.name as string, tagline: data.tagline as string, nav: data.nav as Site['nav'] }, library, pages };
}

/** @clause CNT-CHK-1 */
export async function checkSite(root: string, site: string, templates: readonly TemplateDeclaration[]): Promise<SiteResult> {
  const loaded = await loadSite(root, site, templates);
  if (!loaded.ok) return loaded;
  const problems: Problem[] = [];
  const images = new Map(loaded.library.images.map(image => [image.id, image]));
  for (const page of loaded.pages) {
    const add = (field: string, message: string) => { problems.push({ file: page.file, field, message }); };
    const declaration = templates.find(t => t.name === page.template && t.view === page.view)!;
    for (const diagnostic of checkContent(declaration, page.content)) add(`content.${diagnostic.slot}`, diagnostic.message);
    const reference = (value: unknown, field: string, piece: boolean) => {
      if (!text(value)) { add(field, 'Expected a nonblank library ID'); return; }
      const image = images.get(value);
      if (!image || (piece && !image.piece)) add(field, piece ? 'Expected an existing piece ID' : 'Expected an existing image ID');
    };
    const visit = (value: unknown, field: string) => {
      if (Array.isArray(value)) value.forEach((child, i) => visit(child, `${field}[${i}]`));
      else if (object(value)) for (const [key, child] of Object.entries(value)) {
        const path = `${field}.${key}`;
        if (key === 'image' || key === 'piece') reference(child, path, key === 'piece');
        if (['images', 'pieces', 'featuredPieces'].includes(key)) {
          if (!Array.isArray(child)) add(path, 'Expected an array of library IDs');
          else child.forEach((id, i) => reference(id, `${path}[${i}]`, key !== 'images'));
        }
        visit(child, path);
      }
    };
    visit(page.content, 'content');
  }
  return problems.length ? { ok: false, problems } : loaded;
}
