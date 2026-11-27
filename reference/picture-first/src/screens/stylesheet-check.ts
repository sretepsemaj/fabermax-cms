import { lstat, readdir, readFile } from 'node:fs/promises';
import { resolve, join } from 'node:path';

export interface StylesheetDiagnostic {
  clause: 'SCR-DEF-2' | 'SCR-DEF-3';
  file: string;
  line: number;
  message: string;
}
interface Token { text: string; line: number }

// Strings and URL payloads are opaque; comments disappear without moving source lines.
function tokens(css: string): Token[] {
  const out: Token[] = [];
  const pattern = /\/\*[\s\S]*?\*\/|"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|url\((?:\\[\s\S]|"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|[^)"'])*\)|[+-]?(?:\d*\.\d+|\d+)(?:e[+-]?\d+)?(?:[a-z_\u0080-\uFFFF][\w\u0080-\uFFFF-]*)?|(?:--|-?[a-z_\u0080-\uFFFF])[\w\u0080-\uFFFF-]*|\s+|./gi;
  let line = 1;
  for (const match of css.matchAll(pattern)) {
    const raw = match[0];
    if (!/^\s|^\/\*/.test(raw)) {
      out.push({ text: /^(?:["']|url\()/i.test(raw) ? '<opaque>' : raw.replace(/[A-Z]/g, c => c.toLowerCase()), line });
    }
    line += (raw.match(/\r\n|\r|\n/g) ?? []).length;
  }
  return out;
}
const feature = /^(?:(?:min|max)-)?(?:device-)?(?:width|aspect-ratio)$/;
const dimension = /^[+-]?(?:\d*\.\d+|\d+)(?:e[+-]?\d+)?(?:vh|dvh|lvh)$/;
const compare = (a: StylesheetDiagnostic, b: StylesheetDiagnostic) =>
  (a.file < b.file ? -1 : a.file > b.file ? 1 : 0) || a.line - b.line || a.clause.localeCompare(b.clause);

export function checkStylesheet(css: string, file: string): StylesheetDiagnostic[] {
  const ts = tokens(css);
  const issues: StylesheetDiagnostic[] = [];
  function report(clause: StylesheetDiagnostic['clause'], token: Token) {
    issues.push({ clause, file, line: token.line, message: clause === 'SCR-DEF-2'
      ? 'Width/aspect-ratio media features must be replaced with a named screen custom-media query.'
      : 'Use svh instead of vh, dvh, or lvh in physical height declarations.' });
  }
  function query(start: number, end: number) {
    let depth = 0;
    for (let i = start; i < end; i++) {
      // Import layer/supports arguments are not media conditions.
      if (['supports', 'layer'].includes(ts[i].text) && ts[i + 1]?.text === '(') {
        let nested = 1;
        i += 2;
        for (; i < end && nested; i++) {
          if (ts[i].text === '(') nested++;
          if (ts[i].text === ')') nested--;
        }
        i--;
        continue;
      }
      const text = ts[i].text;
      if (text === '(') depth++;
      if (text === ')') depth--;
      if (depth && feature.test(text)) {
        const before = ts[i - 1]?.text;
        const after = ts[i + 1]?.text;
        if ((before === '(' && [':', ')', '<', '>', '='].includes(after)) || ['<', '>', '='].includes(before)) return true;
      }
    }
    return false;
  }
  function block(start: number, declarations: boolean): number {
    let i = start;
    while (i < ts.length && ts[i].text !== '}') {
      if (ts[i].text === ';') { i++; continue; }
      const first = i;
      const at = ts[i].text === '@';
      const custom = declarations && ts[i].text.startsWith('--') && ts[i + 1]?.text === ':';
      let parens = 0, brackets = 0, braces = 0;
      for (; i < ts.length; i++) {
        const t = ts[i].text;
        if (!parens && !brackets && !braces && (t === ';' || t === '}' || (t === '{' && !custom))) break;
        if (t === '(') parens++;
        if (t === ')') parens--;
        if (t === '[') brackets++;
        if (t === ']') brackets--;
        if (custom && t === '{') braces++;
        if (custom && t === '}') braces--;
      }
      if (at && ['media', 'custom-media', 'import'].includes(ts[first + 1]?.text) && query(first + 2, i)) report('SCR-DEF-2', ts[first]);
      if (!at && declarations && ts[i]?.text !== '{' && /^(?:height|min-height|max-height)$/.test(ts[first].text) && ts[first + 1]?.text === ':' && ts.slice(first + 2, i).some(t => dimension.test(t.text))) report('SCR-DEF-3', ts[first]);
      if (ts[i]?.text === '{') i = block(i + 1, true);
      else if (ts[i]?.text === ';') i++;
      else break;
    }
    return i + 1;
  }
  block(0, false);
  return issues.sort(compare);
}

export async function checkStylesheets(projectRoot: string): Promise<StylesheetDiagnostic[]> {
  const issues: StylesheetDiagnostic[] = [];
  async function visit(path: string) {
    const stat = await lstat(path);
    if (stat.isSymbolicLink()) return;
    if (stat.isDirectory()) {
      for (const name of (await readdir(path)).sort()) await visit(join(path, name));
    } else if (stat.isFile() && path.endsWith('.css')) {
      issues.push(...checkStylesheet(await readFile(path, 'utf8'), path));
    }
  }
  for (const root of ['src/templates', 'src/skins']) await visit(resolve(projectRoot, root));
  return issues.sort(compare);
}
