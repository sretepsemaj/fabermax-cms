// A site's text sizes and spacing, worked out from three plain choices in its
// theme, so every page and section uses the same steps. Sizes are in rem.

export type ThemeTextSize = 'smaller' | 'standard' | 'larger';
export type ThemeContrast = 'subtle' | 'balanced' | 'dramatic';
export type ThemeSpacing = 'compact' | 'comfortable' | 'airy';

export type ThemeScaleChoices = {
	text_size: ThemeTextSize;
	contrast: ThemeContrast;
	spacing: ThemeSpacing;
};

export const THEME_TEXT_SIZES: readonly ThemeTextSize[] = ['smaller', 'standard', 'larger'];
export const THEME_CONTRASTS: readonly ThemeContrast[] = ['subtle', 'balanced', 'dramatic'];
export const THEME_SPACINGS: readonly ThemeSpacing[] = ['compact', 'comfortable', 'airy'];
export const DEFAULT_THEME_SCALE: ThemeScaleChoices = { text_size: 'standard', contrast: 'balanced', spacing: 'comfortable' };

export type SiteTextTokens = Record<'small' | 'body' | 'lead' | 'h4' | 'h3' | 'h2' | 'h1' | 'display', string>;
export type SiteSpaceTokens = Record<'1' | '2' | '3' | '4' | '5' | '6' | 'section', string>;

// Body text size.
const BASE: Record<ThemeTextSize, number> = { smaller: 0.9375, standard: 1, larger: 1.125 };
// Each heading level is this much bigger than the one below it.
const RATIO: Record<ThemeContrast, number> = { subtle: 1.15, balanced: 1.25, dramatic: 1.333 };
// Every spacing step is multiplied by this.
const ROOM: Record<ThemeSpacing, number> = { compact: 0.75, comfortable: 1, airy: 1.3 };
const SPACE_STEPS = { 1: 0.25, 2: 0.5, 3: 1, 4: 1.5, 5: 2.5, 6: 4, section: 5 } as const;

const rem = (value: number) => `${Number(value.toFixed(3))}rem`;

export function siteTextTokens(scale: ThemeScaleChoices): SiteTextTokens {
	const base = BASE[scale.text_size];
	const ratio = RATIO[scale.contrast];
	const step = (power: number) => base * ratio ** power;
	return {
		small: rem(base * 0.875),
		body: rem(base),
		lead: rem(step(0.5)),
		h4: rem(step(1)),
		h3: rem(step(2)),
		h2: rem(step(3)),
		// The two largest shrink on phones, to sizes that keep a short heading on
		// two lines at 390px (1.75rem and 1.95rem on the defaults).
		h1: `clamp(${rem(step(2.5))}, 1rem + 3vw, ${rem(step(4))})`,
		display: `clamp(${rem(step(3))}, 1rem + 4.5vw, ${rem(step(5))})`,
	};
}

export function siteSpaceTokens(scale: ThemeScaleChoices): SiteSpaceTokens {
	const room = ROOM[scale.spacing];
	return Object.fromEntries(
		Object.entries(SPACE_STEPS).map(([name, value]) => [name, rem(value * room)]),
	) as SiteSpaceTokens;
}
