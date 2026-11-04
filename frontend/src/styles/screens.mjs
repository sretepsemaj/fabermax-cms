// The screens every scene is designed for: a phone, a tablet and a laptop, upright or
// sideways (the Picture first skin's rules, skins/picture-first/README.md).
// The frontend's copy of backend app/cms/screens.py (tests/cms/test_screens.py keeps
// them the same). Shared styles and pages name a screen, `@media (--laptop) { ... }`,
// and the build turns the name into its query (namedScreens, in astro.config.mjs).
export const SCREEN_QUERIES = {
	'phone': '(max-width: 599.98px), (max-width: 639.98px) and (min-aspect-ratio: 5/4)',
	'tablet': '(min-width: 600px) and (max-aspect-ratio: 5/4)',
	'tablet-up': '(min-width: 640px), (min-width: 600px) and (max-aspect-ratio: 5/4)',
	'sideways': '(min-aspect-ratio: 5/4) and (min-width: 640px)',
	'laptop': '(min-aspect-ratio: 5/4) and (min-width: 1100px)',
};

/** A PostCSS step: each @media (--name) becomes the named screen's query. */
export function namedScreens() {
	return {
		postcssPlugin: 'fabermax-named-screens',
		AtRule: {
			media(rule) {
				rule.params = rule.params.replace(/\(--([a-z-]+)\)/g, (whole, name) => {
					const query = SCREEN_QUERIES[name];
					if (!query) throw rule.error(`There is no screen called --${name}; use one of ${Object.keys(SCREEN_QUERIES).join(', ')}.`);
					// A screen that is a list of queries stands alone: an "and" would reach only its last part.
					if (query.includes(',') && rule.params.trim() !== whole) throw rule.error(`--${name} is a list of queries and stands alone in its @media.`);
					return query;
				});
			},
		},
	};
}
namedScreens.postcss = true;
