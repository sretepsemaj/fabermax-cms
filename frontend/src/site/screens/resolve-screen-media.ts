import { SCREENS } from './screens.ts';

/**
 * Resolve named screens, optionally constrained by max-height; not a general CSS compiler.
 * @clause DES-SCR-1, DES-SID-1
 */
export function resolveScreenMedia(css: string): string {
  let output = '', i = 0, start = true;
  // Mask lexical literals while retaining offsets for exact source slicing.
  const masked = css.replace(/\/\*[\s\S]*?\*\/|"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|url\((?:\\[\s\S]|[^)])*\)/gi, s => ' '.repeat(s.length));
  let parentheses = 0;
  while (i < css.length) {
    const c = masked[i];
    // Custom-property values can contain balanced blocks, including inert
    // at-rule-looking text. Consume the entire value before scanning rules.
    if (start && c === '-' && /^--[\w-]+\s*:/.test(masked.slice(i))) {
      let end = i;
      const blocks: string[] = [];
      while (end < css.length) {
        const valueChar = masked[end];
        if (!blocks.length && (valueChar === ';' || valueChar === '}')) break;
        if ('{(['.includes(valueChar)) blocks.push(valueChar);
        else if ('})]'.includes(valueChar)) blocks.pop();
        end++;
      }
      output += css.slice(i, end);
      i = end;
      start = false;
      continue;
    }
    if (start && c === '@') {
      const at = /^@(media|custom-media)\b/i.exec(masked.slice(i));
      if (at) {
        let end = i + at[0].length;
        while (end < css.length && !'{;'.includes(masked[end])) end++;
        const prelude = masked.slice(i + at[0].length, end).trim();
        if (at[1].toLowerCase() === 'custom-media') {
          const n = /^--([\w-]+)/.exec(prelude)?.[1];
          if (!SCREENS.some(s => s.name === n)) throw new Error(`Unknown screen: ${n ?? prelude}`);
          if (masked[end] !== ';') throw new Error('Malformed custom-media declaration');
          i = end + 1; continue;
        }
        const names = [...prelude.matchAll(/\(\s*--([\w-]+)\s*\)/g)];
        for (const [, n] of names) if (!SCREENS.some(s => s.name === n)) throw new Error(`Unknown screen: ${n}`);
        if (names.length) {
          const single = /^\(\s*--([\w-]+)\s*\)(\s+and\s+\(max-height:\s*\d+(?:\.\d+)?px\))?$/.exec(prelude);
          if (!single) throw new Error('Compound named screen conditions are unsupported');
          const screen = SCREENS.find(s => s.name === single[1])!;
          output += `@media ${screen.query ?? 'all'}${single[2] ?? ''} `;
          i = end; continue;
        }
      }
    }
    output += css[i++];
    if (c === '(') parentheses++;
    if (c === ')') parentheses--;
    if (!parentheses) {
      if ('{};'.includes(c)) start = true;
      else if (c.trim()) start = false;
    }
  }
  return output;
}
