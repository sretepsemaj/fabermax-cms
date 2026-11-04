// A picture's smaller sizes, for an img's srcset, so a phone loads a small file
// and a laptop a sharp one. The backend makes them beside the main file
// (services/media/images/sizes.py): <folder>/webp/<key>.webp has
// <folder>/sizes/<key>-640.webp and -1280.webp, never wider than the main file.
import { withBasePath } from '../../../../lib/publicPath';

const SIZE_WIDTHS = [640, 1280];
// The main file is at most this wide (older pictures 1600).
const MAIN_WIDTH = 2048;
const MAIN_FILE = /^(\/media\/.+)\/webp\/([^/?#]+)\.webp$/;

/** The srcset of a picture's main file; undefined for anything else (a thumbnail, an outside link). */
export function pictureSrcset(path: string | null | undefined): string | undefined {
	const match = MAIN_FILE.exec(String(path || '').trim());
	if (!match) return undefined;
	const [, folder, key] = match;
	const sizes = SIZE_WIDTHS.map((width) => `${withBasePath(`${folder}/sizes/${key}-${width}.webp`)} ${width}w`);
	return [...sizes, `${withBasePath(match[0])} ${MAIN_WIDTH}w`].join(', ');
}

/** How wide a picture shows, for the browser to pick its size. */
export const PICTURE_WIDTH = {
	/** A lazy picture whose width depends on its layout: the browser measures it. */
	measured: 'auto, 100vw',
	/** A picture across the whole screen (scroll-in scenes, Flow). */
	screen: '100vw',
} as const;
