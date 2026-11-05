// A picture's smaller sizes, for an img's srcset, so a phone loads a small file
// and a laptop a sharp one. The backend makes them beside the main file
// (services/media/images/sizes.py): <folder>/webp/<key>.webp has
// <folder>/sizes/<key>-640.webp and -1280.webp, never wider than the main file.
//
// Each width in a srcset must be the file's real width: the browser sizes the
// picture from it, so a 900px file listed as 1280w draws smaller than it should.
// So a srcset needs the picture's width, and lists only the sizes narrower than
// its main file; a picture whose width is not known gets none.
import { withBasePath } from '../../../../lib/publicPath';

const SIZE_WIDTHS = [640, 1280];
// The main file is at most this wide. Pictures saved since 2026-11-04 may be up to
// 2048px; listing those as 1600 only makes the browser pick them a little sooner.
const MAIN_WIDTH = 1600;
const MAIN_FILE = /^(\/media\/.+)\/webp\/([^/?#]+)\.webp$/;

/** The srcset of a picture's main file of this (stored) width; undefined when there is nothing smaller to offer. */
export function pictureSrcset(path: string | null | undefined, width: number | null | undefined): string | undefined {
	const match = MAIN_FILE.exec(String(path || '').trim());
	if (!match || !width || width <= 0) return undefined;
	const main = Math.min(Math.round(width), MAIN_WIDTH);
	const [, folder, key] = match;
	const sizes = SIZE_WIDTHS.filter((size) => size < main).map((size) => `${withBasePath(`${folder}/sizes/${key}-${size}.webp`)} ${size}w`);
	if (sizes.length === 0) return undefined;
	return [...sizes, `${withBasePath(match[0])} ${main}w`].join(', ');
}

/** How wide a picture shows, for the browser to pick its size. Never "auto": with it,
 * Chrome draws a picture without set dimensions 150px tall. */
export const PICTURE_WIDTH = {
	/** Across the whole screen (scroll-in scenes, Flow). */
	screen: '100vw',
	/** In a column: half the screen on a laptop, all of it on a phone. */
	column: '(min-width: 64rem) 50vw, 100vw',
	/** A piece in a store grid (.fm-grid): one across a phone, two on a tablet, three on a laptop. */
	grid: '(min-width: 64rem) 33vw, (min-width: 37.5rem) 50vw, 100vw',
	/** A tile in a grid of three or four (two on a phone). */
	tile: '(min-width: 64rem) 33vw, 50vw',
} as const;
