import assert from 'node:assert/strict';
import { parse } from 'parse5';

/** Read the complete isolated document, decoding HTML attribute escaping exactly once. */
export function previewDocument(html) {
  function frame(node) {
    if (node.tagName === 'iframe') return node;
    return node.childNodes?.map(frame).find(Boolean);
  }
  const source = frame(parse(html))?.attrs.find(attr => attr.name === 'srcdoc')?.value;
  assert.ok(source?.startsWith('<!doctype html>'));
  return source;
}
