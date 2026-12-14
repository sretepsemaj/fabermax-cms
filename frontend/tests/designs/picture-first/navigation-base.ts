// fab-fmcms-33 provenance: supplied pre-edit files, preserved before implementation.
// git show 2a9b300 failed because the supplied worktree .git target is unavailable.
// The .txt fixtures are verbatim sources, NOT candidate-derived documents or goldens.
// Both sides use Node's TS loader, including identical function serialization.
import assert from 'node:assert/strict';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { viewSwitchStyles } from '../../../src/designs/picture-first/templates/media/view-switch.ts';
import { resolveScreenMedia } from '../../../src/designs/picture-first/screens/resolve-screen-media.ts';

const root = mkdtempSync(join(tmpdir(), 'navigation-base-'));
cpSync(new URL('../../../src/designs/picture-first/', import.meta.url), root, { recursive: true });
for (const file of ['skin/index.ts', 'templates/media/index.ts', 'templates/media/all.ts', 'templates/media/view-switch.ts', 'site.ts']) {
  writeFileSync(join(root, file), readFileSync(new URL('../../fixtures/nav-base/' + file + '.txt', import.meta.url)));
}
process.once('exit', () => rmSync(root, { recursive: true, force: true }));
export const baseHome = await import(pathToFileURL(join(root, 'templates/home/index.ts')).href);
export const baseMedia = await import(pathToFileURL(join(root, 'templates/media/index.ts')).href);
export const baseAll = await import(pathToFileURL(join(root, 'templates/media/all.ts')).href);
export const baseSkin = await import(pathToFileURL(join(root, 'skin/index.ts')).href);
export const baseSite = await import(pathToFileURL(join(root, 'site.ts')).href);
export const baseNotFound = await import(pathToFileURL(join(root, 'templates/not-found.ts')).href);
const oldSwitch = await import(pathToFileURL(join(root, 'templates/media/view-switch.ts')).href);
const askCss = '.g-ask { margin: 0.5rem 0 0; font-size: 0.8125rem; letter-spacing: 0.08em; text-transform: uppercase; }\n';
export const oldRemainder = (html: string) => html.replace(resolveScreenMedia(oldSwitch.viewSwitchStyles), '').replace(/<div class="g-view-row">[^]*?<\/div>/g, '').replace(/<p(?: class="g-ask")?><a href="[^"]*">Ask about this piece →<\/a><\/p>/g, '').replace(askCss, '');
export const newRemainder = (html: string) => html.replace(resolveScreenMedia(viewSwitchStyles), '').replace(/<a class="g-view"[^>]*>[^]*?<\/a>/g, '');
export const scripts = (html: string) => [...html.matchAll(/<script\b[^>]*>([^]*?)<\/script>/g)].map(m => m[1]);
export function assertDocument(now: string, base: string) {
  assert.equal(newRemainder(now), oldRemainder(base), 'complete document except exact switches and enquiries');
  assert.deepEqual(scripts(now), scripts(base), 'complete serialized script strings');
}
