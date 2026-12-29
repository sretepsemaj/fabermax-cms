import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

// @clause DES-ONE-4
const spec = readFileSync(new URL('../../src/designs/designs.md', import.meta.url), 'utf8');

test('DES-ONE-4 documents one design and keeps superseded rules as tombstones', () => {
  const sections = spec.split(/\n(?=#{1,3} )/);
  for (const section of sections) {
    const [heading, ...paragraphs] = section.trim().split(/\n\s*\n/);
    if (section.includes('\nStatus: Superseded')) {
      assert.equal(paragraphs.length, 1, heading);
      assert.match(paragraphs[0], /^Status: Superseded by \[DES-[A-Z]+-\d+\]\(#des-[a-z]+-\d+\) — [^\n]+$/);
      continue;
    }
    for (const paragraph of paragraphs) {
      if (heading.startsWith('### DES-ONE-') && paragraph.startsWith('*Why:*')) continue;
      assert.doesNotMatch(paragraph, /Classic|explicitly opted-in sites/, heading);
    }
  }
  for (const id of [1, 2, 3, 4]) {
    assert.match(sections.find(s => s.startsWith(`### DES-ONE-${id}\n`)) ?? '', /^Status: Current · Implemented by:/m);
  }
});
