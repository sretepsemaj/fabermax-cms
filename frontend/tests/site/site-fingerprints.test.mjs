import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { drawFingerprint, goldenFor, serialize } from '../support/mary-fingerprint.mjs';

// DES-ORG-5: Joyce's and Wendy's approved pages are held like Mary's.
for (const name of ['joycerobins', 'wendyfostercreative']) {
  test(`DES-ORG-5: ${name} visitor pages and complete publish artifact`, {timeout:360000}, () => {
    const saved = readFileSync(goldenFor(name),'utf8'), expected = JSON.parse(saved);
    const {fingerprint: actual, coverageErrors} = drawFingerprint(name);
    const differences = [...coverageErrors];
    for (const group of ['pages','export']) {
      for (const key of new Set([...Object.keys(expected[group]), ...Object.keys(actual[group])])) {
        let change;
        if (!Object.hasOwn(actual[group],key)) change = 'missing';
        else if (!Object.hasOwn(expected[group],key)) change = 'added';
        else if (actual[group][key] !== expected[group][key]) change = 'changed';
        if (change) differences.push(`${group} ${change}: ${key}`);
      }
    }
    assert.equal(differences.length, 0, differences.join('\n')+`\nRun npm run site:fingerprint ${name} only if the change is deliberate.`);
    assert.equal(saved, serialize(actual), 'Invalid fingerprint format, order or version');
  });
}
