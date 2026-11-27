import assert from "node:assert/strict";
import { test } from "node:test";
import { mkdir, mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { parseLibrary, loadLibrary, libraryImage, longSide, softImages, SOFT_BELOW } from "../../src/media/library.ts";

const fresh = () => ({ schema: "fabermax_library/1", site: "artist-1", images: [
  { id: "piece", original: "a".repeat(64) + ".jpg", width: 1199, height: 800, title: "Work", category: "art", alt: "A work", piece: { medium: "Ink", size: "Small", price: "$5" } },
  { id: "portrait", original: "b".repeat(64) + ".png", width: 800, height: 1200, title: "Portrait", category: "about", alt: "Artist" },
] });
const parse = (v: unknown) => parseLibrary("artist-1", JSON.stringify(v));
function fails(value: unknown, paths: string[]) {
  const result = parse(value);
  assert.equal(result.ok, false);
  if (!result.ok) assert.deepEqual(result.problems.map(p => p.split(": ")[0]), paths);
}

test("Valid pieces, plain images, empty libraries and detached frozen copies (MED-LIB-1)", () => {
  const input = fresh();
  const result = parse(input);
  assert.ok(result.ok);
  assert.deepEqual(result.library, { site: input.site, images: input.images });
  const again = parse(input);
  assert.ok(again.ok);
  assert.deepEqual(again.library, result.library);
  assert.notEqual(again.library, result.library);
  assert.notEqual(again.library.images[0], result.library.images[0]);
  for (const v of [result.library, result.library.images, ...result.library.images, result.library.images[0].piece]) assert.ok(Object.isFrozen(v));
  assert.ok(!Object.isFrozen(input.images[0]));
  assert.ok(!("piece" in result.library.images[1]));
  assert.equal(libraryImage(result.library, "piece"), result.library.images[0]);
  assert.equal(libraryImage(result.library, "missing"), undefined);
  delete (input.images[0].piece as any).price;
  const noPrice = parse(input);
  assert.ok(noPrice.ok);
  assert.ok(!("price" in noPrice.library.images[0].piece!));
  delete (input.images[0].piece as any).size;
  const neither = parse(input);
  assert.ok(neither.ok);
  assert.deepEqual(neither.library.images[0].piece, { medium: "Ink" });
  assert.ok(parse({ ...input, images: [] }).ok);
});

const rules: [string, unknown[]][] = [
  ["schema", [undefined, null, "other"]], ["site", [undefined, "Other", "other-site", "a--b", ""]],
  ["images", [undefined, {}, null]], ["extra", [true]],
  ["images.0", [null, [], "image"]], ["images.0.extra", [true]],
  ["images.0.id", [undefined, "", "Upper", "a--b", "-a", "a-", 2]],
  ["images.0.original", [undefined, "abc.jpg", "A".repeat(64) + ".jpg", "a".repeat(64) + ".gif", "x/" + "a".repeat(64) + ".png"]],
  ...["width", "height"].map(k => [`images.0.${k}`, [undefined, 0, -1, 1.5, "1", null]] as [string, unknown[]]),
  ...["title", "alt"].map(k => [`images.0.${k}`, [undefined, "", "  ", 1]] as [string, unknown[]]),
  ["images.0.category", [undefined, "", "Art", "a--b"]],
  ["images.0.piece", [null, [], "ink"]], ["images.0.piece.extra", [true]],
  ["images.0.piece.medium", [undefined, "", "  ", 1]],
  ["images.0.piece.size", [null, "", "  ", 1, false, [], {}]],
  ["images.0.piece.price", ["", "  ", 1, null]],
];
for (const [path, values] of rules) test(`Reject invalid ${path} alone (MED-LIB-1)`, () => {
  for (const value of values) {
    const input: any = fresh();
    const keys = path.split(".");
    const key = keys.pop()!;
    const parent = keys.reduce((o, k) => o[k], input);
    if (value === undefined) delete parent[key]; else parent[key] = value;
    fails(input, [path.replace(/images\.(\d+)/, "images[$1]")]);
  }
});
test("Trailing line terminators are not slug or original characters (MED-LIB-1)", () => {
  for (const ending of ["\n", "\r", "\r\n", "\u2028", "\u2029"]) {
    for (const key of ["id", "category", "original"] as const) {
      const input = fresh();
      input.images[0][key] += ending;
      fails(input, [`images[0].${key}`]);
    }
    const input = fresh();
    input.site += ending;
    // Matching folder and document names must still fail slug validation.
    const result = parseLibrary(input.site, JSON.stringify(input));
    assert.ok(!result.ok);
    assert.equal(result.problems.length, 1);
    assert.ok(result.problems[0].startsWith("site: "));
  }
});
test("Duplicates, multiple errors and malformed text (MED-LIB-1)", () => {
  for (const key of ["id", "original"] as const) {
    const input = fresh(); input.images[1][key] = input.images[0][key];
    fails(input, [`images[1].${key}`]);
  }
  const input = fresh(); input.images[0].width = 0; input.images[1].alt = "";
  fails(input, ["images[0].width", "images[1].alt"]);
  for (const text of ["", "{", "null", "[]", "42", '"x"', "true"]) {
    const result = parseLibrary("artist-1", text);
    assert.ok(!result.ok);
    assert.equal(result.problems.length, 1);
    assert.ok(result.problems[0].startsWith("library: "));
  }
});
test("Read a temporary library, missing path and invalid folder names (MED-LIB-1)", async () => {
  const root = await mkdtemp(join(tmpdir(), "library-test-"));
  try {
    const dir = join(root, "sites", "artist-1");
    await mkdir(dir, { recursive: true });
    await writeFile(join(dir, "library.json"), JSON.stringify(fresh()));
    assert.deepEqual(await loadLibrary(root, "artist-1"), parse(fresh()));
    const missing = await loadLibrary(root, "missing");
    assert.ok(!missing.ok);
    assert.equal(missing.problems.length, 1);
    assert.ok(missing.problems[0].startsWith("library: "));
    assert.ok(missing.problems[0].includes(join(root, "sites", "missing", "library.json")));
    for (const site of ["..", "../artist-1", "Upper", "", "a--b", ...["\n", "\r", "\r\n", "\u2028", "\u2029"].map(ending => "artist-1" + ending)]) {
      const result = await loadLibrary(root, site);
      assert.ok(!result.ok);
      assert.equal(result.problems.length, 1);
      assert.ok(result.problems[0].startsWith("site: "));
    }
  } finally { await rm(root, { recursive: true, force: true }); }
});
test("Soft boundary, tall and wide images stay in library order (MED-SIZE-2)", () => {
  assert.equal(SOFT_BELOW, 1200);
  const input = fresh();
  input.images.push({ ...input.images[1], id: "tall", original: "c".repeat(64) + ".webp", width: 600, height: 1100 });
  const result = parse(input);
  assert.ok(result.ok);
  assert.equal(longSide(result.library.images[0]), 1199);
  assert.equal(longSide(result.library.images[1]), 1200);
  assert.equal(longSide(result.library.images[2]), 1100);
  assert.deepEqual(softImages(result.library), [{ id: "piece", longSide: 1199 }, { id: "tall", longSide: 1100 }]);
  assert.deepEqual(result.library.images, input.images);
});
