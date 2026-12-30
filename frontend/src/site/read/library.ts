/** @clause DES-CMS-3, DES-PKG-1, DES-TPL-2 */
export interface Piece {
  readonly medium?: string;
  readonly size?: string;
  readonly price?: string;
  readonly description?: string;
}
/** @clause DES-PKG-1, DES-TPL-5 */
export interface LibraryImage {
  readonly id: string;
  readonly original: string;
  readonly width: number;
  readonly height: number;
  readonly title: string;
  readonly category: string;
  readonly categoryLabel?: string;
  readonly alt: string;
  readonly piece?: Piece;
}
/** @clause DES-PKG-1 */
export interface LibraryDocument {
  readonly id: string;
  readonly original: string;
  readonly title: string;
}
/** @clause DES-PKG-1 */
export interface Library {
  readonly site: string;
  readonly images: readonly LibraryImage[];
  readonly documents?: readonly LibraryDocument[];
}
