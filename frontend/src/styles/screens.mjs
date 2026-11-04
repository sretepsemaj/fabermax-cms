// The three screens every scene is designed for: a phone, a tablet and a laptop.
// The frontend's copy of backend app/cms/screens.py (tests/cms/test_screens.py keeps
// them the same). Shared styles and pages name a screen, `@media (--laptop) { ... }`,
// and the build turns the name into its query (namedScreens, in astro.config.mjs).
export const SCREEN_QUERIES = {
	'phone': '(max-width: 47.99rem)',
	'tablet': '(min-width: 48rem) and (max-width: 63.99rem)',
	'tablet-up': '(min-width: 48rem)',
	'below-laptop': '(max-width: 63.99rem)',
	'laptop': '(min-width: 64rem)',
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
					return query;
				});
			},
		},
	};
}
namedScreens.postcss = true;
