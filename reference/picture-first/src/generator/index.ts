import { lstat, mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve, join, dirname, relative } from 'node:path';
import { checkSite } from '../content/site-reader.ts';
import { allTemplates } from '../templates/index.ts';
import { renderMediaIndex, type MediaIndexContent, renderMediaCategory, type MediaCategoryContent } from '../templates/media/index.ts';
import { renderHome, type HomeContent } from '../templates/home/index.ts';
import { renderContentContact, type ContentContactContent, renderContentStory, type ContentStoryContent } from '../templates/content/index.ts';
import { checkOutput } from './check-output.ts';

export interface SkippedPage { file: string; path: string; template: string; view: string | null; reason: string }

/** Build supported checked pages, then validate every emitted page.
 * @clause GEN-BLD-1, GEN-BLD-2, MED-DOC-2
 */
export async function buildSite(repositoryRoot: string, siteId: string, mediaStoreFolder: string, outputFolder: string): Promise<{ skipped: SkippedPage[] }> {
  const skipped: SkippedPage[] = [];
  const checked = await checkSite(repositoryRoot, siteId, allTemplates);
  if (!checked.ok) throw new Error(checked.problems.map(p => `${p.file}: ${p.field}: ${p.message}`).join('\n'));
  const output = resolve(outputFolder);
  const within = (file: string) => { const rel = relative(output, file); if (rel.startsWith('..') || resolve(output, rel) !== file) throw new Error(`${file}: path escapes output`); return file; };
  // The caller's root is trusted; existing descendants must never redirect writes.
  const prepareDestination = async (file: string) => {
    within(file);
    await mkdir(output, {recursive:true});
    const parts = relative(output, file).split(/[\\/]/);
    let current = output;
    for (let i = 0; i < parts.length; i++) {
      current = join(current, parts[i]);
      const directory = i < parts.length - 1;
      let stat;
      try { stat = await lstat(current); }
      catch (error) {
        if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error;
      }
      if (stat) {
        if (stat.isSymbolicLink() || !(directory ? stat.isDirectory() : stat.isFile())) {
          throw new Error(`${current}: unsafe output destination (symlink or wrong file type)`);
        }
      } else if (directory) await mkdir(current);
    }
  };
  const destinations = new Map<string, string>();
  const pages: { file: string; source: string; html: string; story: boolean }[] = [];
  const originals = new Set<string>();
  const documents = new Map<string, { id: string; page: string }>();
  for (const page of checked.pages) {
    const file = within(resolve(output, '.' + page.path, 'index.html'));
    if (destinations.has(file)) throw new Error(`${page.file}: path: duplicate output with ${destinations.get(file)}`);
    destinations.set(file, page.file);
    try {
      const imageUrl = (image: import('../media/library.ts').LibraryImage) => { originals.add(image.original); return `/media/${image.original}`; };
      let html: string;
      if (page.template === 'Home' && page.view === null) html = await renderHome(checked.site, checked.library, page.content as unknown as HomeContent, imageUrl);
      else if (page.template === 'Media' && page.view === 'category') html = await renderMediaCategory(checked.site, checked.library, page.content as unknown as MediaCategoryContent, imageUrl, image => `/contact?piece=${encodeURIComponent(image.id)}`, page.path);
      else if (page.template === 'Media' && page.view === 'index') html = await renderMediaIndex(checked.site, checked.library, page.content as unknown as MediaIndexContent, imageUrl, page.path);
      else if (page.template === 'Content' && page.view === 'story') html = await renderContentStory(checked.site, checked.library, page.content as unknown as ContentStoryContent, imageUrl, document => { documents.set(document.original, { id: document.id, page: page.file }); return `/documents/${document.original}`; }, page.path);
      else if (page.template === 'Content' && page.view === 'contact') html = await renderContentContact(checked.site, checked.library, page.content as unknown as ContentContactContent, imageUrl, page.path);
      else throw new Error(`Unsupported template/view ${page.template}/${page.view}`);
      pages.push({file, source: page.file, html, story: page.template === 'Content'});
    } catch (error) { throw new Error(`${page.file}: content: ${error instanceof Error ? error.message : error}`); }
  }
  const boundary = async (file: string, directory: boolean) => {
    const stat = await lstat(file);
    if (stat.isSymbolicLink() || !(directory ? stat.isDirectory() : stat.isFile())) throw new Error(`Expected non-symlink ${directory ? 'directory' : 'file'}: ${file}`);
  };
  for (const original of [...originals].sort()) {
    const site = resolve(mediaStoreFolder, siteId), folder = join(site, 'originals'), source = join(folder, original);
    try {
      if (original !== original.split(/[\\/]/).pop() || original === '..') throw new Error('Unsafe original');
      await boundary(site, true); await boundary(folder, true); await boundary(source, false);
      const bytes = await readFile(source);
      const target = within(join(output, 'media', original));
      await prepareDestination(target); await writeFile(target, bytes);
    } catch (error) { throw new Error(`${source}: original ${original}, site ${siteId}: ${error instanceof Error ? error.message : error}`); }
  }
  for (const [original, reference] of [...documents].sort(([a], [b]) => a.localeCompare(b))) {
    try {
      if (!/^[a-f0-9]{64}\.pdf$/.test(original)) throw new Error('Unsafe document original');
      const site = resolve(mediaStoreFolder, siteId), folder = join(site, 'originals'), source = join(folder, original);
      await boundary(site, true); await boundary(folder, true); await boundary(source, false);
      const bytes = await readFile(source), target = within(join(output, 'documents', original));
      await prepareDestination(target); await writeFile(target, bytes);
    } catch (error) { throw new Error(`${reference.page}: document ${reference.id}: ${error instanceof Error ? error.message : error}`); }
  }
  for (const page of pages) {
    await checkOutput(page.html, page.source, async url => {
      const file = within(resolve(url.startsWith('/') ? output : dirname(page.file), '.' + (url.startsWith('/') ? url : '/' + url)));
      try { return await readFile(file, 'utf8'); } catch { throw new Error(`${page.source}: GEN-OUT-3: missing linked resource ${url}`); }
    }, { allowExternalLinks: page.story });
    await prepareDestination(page.file); await writeFile(page.file, page.html);
  }
  return { skipped };
}
