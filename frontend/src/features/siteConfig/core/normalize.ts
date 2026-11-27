import { normalizeIdentitySettings } from './identitySettings';
import type { SiteConfig, SiteTheme } from './types';
import { asString, asNumber, asObject } from '../../../lib/normalize';
import { DEFAULT_SITE_FONT_KEY, resolveSiteFontKey } from './theme';

export function normalizeSiteConfig(input: unknown): SiteConfig {
	const data = asObject(input);
	const identity = asObject(data.identity);
	const seoDefaults = asObject(data.seo_defaults);
	const groupedTheme = data.theme && typeof data.theme === 'object' && !Array.isArray(data.theme)
		? (data.theme as SiteTheme)
		: {};
	const hasGroupedShape = Boolean(data.identity || data.seo_defaults);
	const themeFonts = groupedTheme.fonts && typeof groupedTheme.fonts === 'object' && !Array.isArray(groupedTheme.fonts)
		? groupedTheme.fonts
		: undefined;

	return {
		id: asNumber(data.id) ?? 1,
		identity: {
			...normalizeIdentitySettings(identity),
			site_name: (hasGroupedShape ? asString(identity.site_name) : asString(data.site_name)).trim() || 'My Site',
			logo_path: hasGroupedShape ? asString(identity.logo_path) || null : asString(data.logo_path) || null,
			logo_media_key: hasGroupedShape ? asString(identity.logo_media_key) || null : asString(data.logo_media_key) || null,
			logo_thumb_path: hasGroupedShape ? asString(identity.logo_thumb_path) || null : asString(data.logo_thumb_path) || null,
			logo_alt_text: hasGroupedShape ? asString(identity.logo_alt_text) || null : null,
		},
		theme: {
			...groupedTheme,
			fonts: {
				primary: resolveSiteFontKey(asString(themeFonts?.primary) || '') || DEFAULT_SITE_FONT_KEY,
				brand: resolveSiteFontKey(asString(themeFonts?.brand) || '') || null,
				nav: resolveSiteFontKey(asString(themeFonts?.nav) || '') || null,
				heading: resolveSiteFontKey(asString(themeFonts?.heading) || '') || null,
			},
		},
		seo_defaults: {
			title: hasGroupedShape ? asString(seoDefaults.title) || null : asString(data.default_seo_title) || null,
			description:
				hasGroupedShape ? asString(seoDefaults.description) || null : asString(data.default_seo_description) || null,
		},
	};
}
