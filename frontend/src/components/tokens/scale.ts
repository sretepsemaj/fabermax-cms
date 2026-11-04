// A site's text sizes, spacing, motion and picture frames, worked out from plain choices in its
// theme, so every page and section uses the same steps. Sizes are in rem.

export type ThemeTextSize = 'smaller' | 'standard' | 'larger';
export type ThemeContrast = 'subtle' | 'balanced' | 'dramatic';
export type ThemeSpacing = 'compact' | 'comfortable' | 'airy';
export type ThemeMotion = 'none' | 'subtle' | 'lively';
// How pieces sit in their frames: whole (never cropped, for art) or filled (cropped to fill, for products).
export type ThemePictures = 'whole' | 'filled';

export type ThemeScaleChoices = {
	text_size: ThemeTextSize;
	contrast: ThemeContrast;
	spacing: ThemeSpacing;
	motion: ThemeMotion;
	pictures: ThemePictures;
};

export const THEME_TEXT_SIZES: readonly ThemeTextSize[] = ['smaller', 'standard', 'larger'];
export const THEME_CONTRASTS: readonly ThemeContrast[] = ['subtle', 'balanced', 'dramatic'];
export const THEME_SPACINGS: readonly ThemeSpacing[] = ['compact', 'comfortable', 'airy'];
export const THEME_MOTIONS: readonly ThemeMotion[] = ['none', 'subtle', 'lively'];
export const THEME_PICTURES: readonly ThemePictures[] = ['whole', 'filled'];
export const DEFAULT_THEME_SCALE: ThemeScaleChoices = { text_size: 'standard', contrast: 'balanced', spacing: 'comfortable', motion: 'subtle', pictures: 'whole' };

export type SiteTextTokens = Record<'small' | 'body' | 'lead' | 'h4' | 'h3' | 'h2' | 'h1' | 'display', string>;
export type SitePictureTokens = Record<'fit', string>;
export type SiteSpaceTokens = Record<'1' | '2' | '3' | '4' | '5' | '6' | 'section', string>;
export type SiteMotionTokens = Record<
	'distance' | 'fade' | 'stagger' | 'zoom' | 'drift' | 'enter' | 'marquee' | 'marquee-state' | 'scroll' | 'toggle'
	| 'scene-distance' | 'scene-scale' | 'dive' | 'grow', string
>;

// What each motion choice means for the motion roles in components.css: how far a part
// rises and how faint it starts, how far apart items arriving in turn are, how much a
// photo grows under the pointer, how far a hero photo drifts, how long an opening
// arrival takes, how much a scroll-in story's photo grows as it is scrolled into, how long a
// piece's photo takes to grow into its own page, and for
// a moving gallery how long a row takes to drift to its end, whether it moves at all,
// whether its rows are swiped instead, and whether its pause button shows.
// "none" moves nothing; visitors who ask for less motion get none anyway.
const MOTION: Record<ThemeMotion, SiteMotionTokens> = {
	none: { distance: '0rem', fade: '1', stagger: '0rem', zoom: '1', drift: '0rem', enter: '0s', marquee: '70s', 'marquee-state': 'paused', scroll: 'auto', toggle: 'none', 'scene-distance': '0rem', 'scene-scale': '1', dive: '1', grow: '0s' },
	subtle: { distance: '0.75rem', fade: '0.35', stagger: '0.75rem', zoom: '1.03', drift: '0rem', enter: '0.6s', marquee: '70s', 'marquee-state': 'running', scroll: 'clip', toggle: 'inline-flex', 'scene-distance': '1.5rem', 'scene-scale': '0.985', dive: '1.3', grow: '0.45s' },
	lively: { distance: '2rem', fade: '0', stagger: '2rem', zoom: '1.06', drift: '3rem', enter: '0.9s', marquee: '40s', 'marquee-state': 'running', scroll: 'clip', toggle: 'inline-flex', 'scene-distance': '3rem', 'scene-scale': '0.97', dive: '1.7', grow: '0.6s' },
};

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

export function siteMotionTokens(scale: ThemeScaleChoices): SiteMotionTokens {
	return MOTION[scale.motion] ?? MOTION.subtle;
}

// How a piece's photo fills its frame (object-fit), from the pictures choice.
export function sitePictureTokens(scale: ThemeScaleChoices): SitePictureTokens {
	return { fit: scale.pictures === 'filled' ? 'cover' : 'contain' };
}

export function siteSpaceTokens(scale: ThemeScaleChoices): SiteSpaceTokens {
	const room = ROOM[scale.spacing];
	return Object.fromEntries(
		Object.entries(SPACE_STEPS).map(([name, value]) => [name, rem(value * room)]),
	) as SiteSpaceTokens;
}
