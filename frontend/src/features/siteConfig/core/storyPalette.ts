import { normalizeHexColor } from '../../../lib/cssColor';
import { PALETTE_KEYS, type PaletteColors } from './palette';
import { DEFAULT_SITE_THEME } from './theme/defaults';
import { resolveSiteTheme } from './theme/resolver';
import type { SiteConfig, ResolvedSiteTheme } from './types';

function fromSiteColors({ page, button, footer }: ResolvedSiteTheme['colors']): PaletteColors {
	return { background: page.bg, surface: page.panel, text: page.text, soft_text: page.text_muted,
		brand: button.bg, accent: button.bg, dark: footer.bg };
}

/** Usually the API has already resolved all seven dots. Older fixtures may have only site colours. */
export function storyPalette(site?: SiteConfig | null) {
	const palette = site?.theme?.colors?.palette;
	const legacy = fromSiteColors(resolveSiteTheme(site?.theme).colors);
	const dots = fromSiteColors(DEFAULT_SITE_THEME.colors);
	for (const key of PALETTE_KEYS) dots[key] = normalizeHexColor(palette?.[key]) ?? normalizeHexColor(legacy[key]) ?? dots[key];
	const wall = palette?.background;
	return { dots, custom: site?.theme?.story_words_colors ?? [],
		background: site?.identity.look === 'own' && wall && /^#(?:[a-f\d]{3}|[a-f\d]{6})$/i.test(wall)
			? normalizeHexColor(wall)! : '#fbfbf9' };
}
