// The site's seven named colors on the admin side (orion/workflows/palette-plan.md):
// their names, the readability check shown while picking, and a palette from one color.
import { normalizeHexColor } from '../../../../lib/cssColor';
import { contrast, mix, turnHue } from './colors';

export const PALETTE_KEYS = ['background', 'surface', 'text', 'soft_text', 'brand', 'accent', 'dark'] as const;
export type PaletteKey = (typeof PALETTE_KEYS)[number];
export type PaletteColors = Record<PaletteKey, string>;

export const PALETTE_NAMES: Record<PaletteKey, string> = {
	background: 'Background',
	surface: 'Surface',
	text: 'Text',
	soft_text: 'Soft text',
	brand: 'Brand',
	accent: 'Accent',
	dark: 'Dark',
};

// Words must read at least this well on what they sit on (WCAG AA), as the backend checks.
export const READABLE = 4.5;
const PAIRS: Array<[PaletteKey, PaletteKey]> = [['text', 'background'], ['text', 'surface'], ['soft_text', 'background']];

export type PaletteProblem = { words: PaletteKey; ground: PaletteKey; ratio: number };

export function paletteProblems(palette: PaletteColors): PaletteProblem[] {
	return PAIRS.flatMap(([words, ground]) => {
		const first = normalizeHexColor(palette[words]);
		const second = normalizeHexColor(palette[ground]);
		if (!first || !second) return [];
		const ratio = contrast(first, second);
		return ratio < READABLE ? [{ words, ground, ratio }] : [];
	});
}

// Words on `color`: the palette's Background or Text, whichever reads better.
export function wordsOn(color: string, palette: PaletteColors): string {
	return contrast(palette.background, color) >= contrast(palette.text, color) ? palette.background : palette.text;
}

// A whole palette from one brand color: soft neutrals tinted with it, an accent across
// the color wheel, and readable text. Light or dark.
export function paletteFromOneColor(brand: string, mode: 'light' | 'dark'): PaletteColors {
	const palette: PaletteColors =
		mode === 'dark'
			? {
				background: mix(brand, '#0e1014', 0.1),
				surface: mix(brand, '#1a1d23', 0.14),
				text: mix(brand, '#f5f5f4', 0.04),
				soft_text: mix(brand, '#b4b8c2', 0.12),
				brand,
				accent: turnHue(brand, 150),
				dark: mix(brand, '#050608', 0.12),
			}
			: {
				background: mix(brand, '#ffffff', 0.03),
				surface: mix(brand, '#ffffff', 0.08),
				text: mix(brand, '#16181d', 0.1),
				soft_text: mix(brand, '#575c68', 0.15),
				brand,
				accent: turnHue(brand, 150),
				dark: mix(brand, '#16181d', 0.2),
			};
	// A strong brand can tint Soft text too far; move it toward Text until it reads.
	for (let step = 0.2; paletteProblems(palette).some((problem) => problem.words === 'soft_text') && step < 1; step += 0.2) {
		palette.soft_text = mix(palette.text, palette.soft_text, step);
	}
	return palette;
}
