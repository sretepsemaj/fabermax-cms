import type { StorySection } from './index.ts';

/**
 * Collect only the word rules used by this document.
 * @clause DES-CRD-4
 */
export function wordClasses(section: StorySection, rules: Set<string>): string {
  const classes = [];
  const align = section.words_align;
  if (align === 'left' || align === 'center') {
    classes.push(`c-align-${align}`);
    rules.add(`.c-track.c-align-${align} .g-words { text-align: ${align}; }`);
  }
  const color = section.words_color;
  if (typeof color === 'string' && /^#[0-9a-f]{6}$/i.test(color)) {
    const name = `c-ink-${color.slice(1)}`;
    classes.push(name);
    // Include descendants: own-look sets explicit colours on the eyebrow and links.
    rules.add(`.c-track.${name} .g-words, .c-track.${name} .g-words * { color: ${color}; }`);
  }
  const size = section.words_size;
  if (size === 'smaller' || size === 'larger' || size === 'normal') {
    classes.push('c-word-size', `c-word-${size}`);
    rules.add(`.c-word-${size} { --word-scale: ${size === 'smaller' ? 0.875 : size === 'larger' ? 1.2 : 1}; }`);
    rules.add(sizeRules);
  }
  return classes.map(name => ` ${name}`).join('');
}

// The body inherits the responsive track font (including short sideways). Headings,
// labels and actions have their own rem scales in the base and Content styles.
const sizeRules = `
.c-word-size .c-body { font-size: calc(1em * var(--word-scale)); }
.c-word-size .g-eyebrow { font-size: calc(.7rem * var(--word-scale)); }
.c-word-size .g-ask { font-size: calc(.8125rem * var(--word-scale)); }
.c-word-size { --word-heading: 1.75rem; }
@media (--tablet) { .c-word-size { --word-heading: 2.25rem; } }
@media (--sideways) { .c-word-size { --word-heading: 2.1rem; } }
@media (--laptop) { .c-word-size { --word-heading: 2.75rem; } }
@media (--sideways) and (max-height: 500px) { .c-word-size { --word-heading: 1.5rem; } }
.c-track.c-word-size .g-words h2 { font-size: calc(var(--word-heading) * var(--word-scale)); }
`;
