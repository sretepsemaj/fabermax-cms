import { readFile } from "node:fs/promises";
import { join } from "node:path";

/** @clause MED-LIB-1 */
export interface Piece {
  readonly medium: string;
  readonly size?: string;
  readonly price?: string;
}
/** @clause MED-LIB-1 */
export interface LibraryImage {
  readonly id: string;
  readonly original: string;
  readonly width: number;
  readonly height: number;
  readonly title: string;
  readonly category: string;
  readonly alt: string;
  readonly piece?: Piece;
}
/** @clause MED-DOC-1 */
export interface LibraryDocument {
  readonly id: string;
  readonly original: string;
  readonly title: string;
}
/** @clause MED-DOC-1, MED-LIB-1 */
export interface Library {
  readonly site: string;
  readonly images: readonly LibraryImage[];
  readonly documents?: readonly LibraryDocument[];
}
/** @clause MED-LIB-1 */
export type LibraryResult =
  | { readonly ok: true; readonly library: Library }
  | { readonly ok: false; readonly problems: readonly string[] };
/** @clause MED-SIZE-2 */
export interface SoftImage {
  readonly id: string;
  readonly longSide: number;
}
/** @clause MED-SIZE-2 */
export const SOFT_BELOW = 1200;

const slug = (v: unknown): v is string => typeof v === "string" && /^[a-z0-9]+(?:-[a-z0-9]+)*(?![\s\S])/.test(v);
const object = (v: unknown): v is Record<string, unknown> => v !== null && typeof v === "object" && !Array.isArray(v);
const textValue = (v: unknown) => typeof v === "string" && v.trim().length > 0;

/** @clause MED-DOC-1, MED-LIB-1 */
export function parseLibrary(site: string, text: string): LibraryResult {
  let value: unknown;
  try { value = JSON.parse(text); }
  catch { return { ok: false, problems: ["library: invalid JSON"] }; }
  if (!object(value)) return { ok: false, problems: ["library: expected an object"] };
  const problems: string[] = [];
  const check = (valid: boolean, path: string, reason: string) => {
    if (!valid) problems.push(`${path}: ${reason}`);
  };
  const fields = (v: Record<string, unknown>, allowed: string[], prefix = "") => {
    for (const key of Object.keys(v)) check(allowed.includes(key), prefix + key, "field is not allowed");
  };
  fields(value, ["schema", "site", "images", "documents"]);
  check(value.schema === "fabermax_library/1", "schema", "expected fabermax_library/1");
  check(slug(site) && slug(value.site) && value.site === site, "site", "expected a slug matching the site folder");
  check(Array.isArray(value.images), "images", "expected an array");
  const ids = new Set<string>();
  const originals = new Set<string>();
  if (Array.isArray(value.images)) value.images.forEach((image, i) => {
    const path = `images[${i}]`;
    if (!object(image)) { check(false, path, "expected an object"); return; }
    fields(image, ["id", "original", "width", "height", "title", "category", "alt", "piece"], path + ".");
    check(slug(image.id), path + ".id", "expected a slug");
    check(typeof image.original === "string" && /^[a-f0-9]{64}\.(jpg|png|webp)(?![\s\S])/.test(image.original), path + ".original", "expected a lowercase SHA-256 file name with jpg, png or webp extension");
    for (const [key, seen] of [["id", ids], ["original", originals]] as const) {
      if (typeof image[key] === "string") {
        check(!seen.has(image[key]), `${path}.${key}`, "already used by an earlier image");
        seen.add(image[key]);
      }
    }
    for (const key of ["width", "height"]) check(typeof image[key] === "number" && Number.isInteger(image[key]) && image[key] >= 1, `${path}.${key}`, "expected a whole number at least 1");
    for (const key of ["title", "alt"]) check(textValue(image[key]), `${path}.${key}`, "expected nonblank text");
    check(slug(image.category), path + ".category", "expected a slug");
    if (Object.hasOwn(image, "piece")) {
      if (!object(image.piece)) check(false, path + ".piece", "expected an object");
      else {
        fields(image.piece, ["medium", "size", "price"], path + ".piece.");
        for (const key of ["medium", ...["size", "price"].filter(key => Object.hasOwn(image.piece!, key))]) check(textValue(image.piece[key]), `${path}.piece.${key}`, "expected nonblank text");
      }
    }
  });
  if (Object.hasOwn(value, "documents")) {
    check(Array.isArray(value.documents), "documents", "expected an array");
    if (Array.isArray(value.documents)) value.documents.forEach((document, i) => {
      const path = `documents[${i}]`;
      if (!object(document)) { check(false, path, "expected an object"); return; }
      fields(document, ["id", "original", "title"], path + ".");
      check(slug(document.id), path + ".id", "expected a slug");
      check(typeof document.original === "string" && /^[a-f0-9]{64}\.pdf(?![\s\S])/.test(document.original), path + ".original", "expected a lowercase SHA-256 file name with pdf extension");
      check(textValue(document.title), path + ".title", "expected nonblank text");
      for (const [key, seen] of [["id", ids], ["original", originals]] as const) {
        if (typeof document[key] === "string") {
          check(!seen.has(document[key]), `${path}.${key}`, "already used by an earlier entry");
          seen.add(document[key]);
        }
      }
    });
  }
  if (problems.length) return { ok: false, problems };
  // JSON parsing owns these objects; no reference to them has escaped.
  const images = value.images as LibraryImage[];
  for (const image of images) {
    if (image.piece) Object.freeze(image.piece);
    Object.freeze(image);
  }
  const documents = value.documents as LibraryDocument[] | undefined;
  if (documents) { for (const document of documents) Object.freeze(document); Object.freeze(documents); }
  return { ok: true, library: Object.freeze({ site, images: Object.freeze(images), ...(documents ? { documents } : {}) }) };
}

/** @clause MED-DOC-1, MED-LIB-1 */
export async function loadLibrary(root: string, site: string): Promise<LibraryResult> {
  if (!slug(site)) return { ok: false, problems: ["site: expected a slug"] };
  const path = join(root, "sites", site, "library.json");
  let text: string;
  try { text = await readFile(path, "utf8"); }
  catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return { ok: false, problems: [`library: missing file ${path}`] };
    throw error;
  }
  return parseLibrary(site, text);
}
/** @clause MED-LIB-1 */
export function libraryImage(library: Library, id: string): LibraryImage | undefined {
  return library.images.find(image => image.id === id);
}
/** @clause MED-DOC-1 */
export function libraryDocument(library: Library, id: string): LibraryDocument | undefined {
  return library.documents?.find(document => document.id === id);
}
/** @clause MED-SIZE-2 */
export function longSide(image: LibraryImage): number {
  return Math.max(image.width, image.height);
}
/** @clause MED-SIZE-2 */
export function softImages(library: Library): readonly SoftImage[] {
  return library.images.filter(image => longSide(image) < SOFT_BELOW).map(image => ({ id: image.id, longSide: longSide(image) }));
}
