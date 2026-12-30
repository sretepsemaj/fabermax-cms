import { parseIdentitySettings } from '../../core/identitySettings';
import { normalizeHexColor } from '../../../../lib/cssColor';
import { PALETTE_KEYS } from '../../core/palette';
import type { PaletteSource, SiteConfigReplacePayload, SiteThemePalette } from '../../core/types';
import { KEEP_SAVED_FONT } from './themeFields';

function text(form: FormData, name: string) {
	return String(form.get(name) ?? '').trim() || null;
}

function parsePalette(form: FormData): SiteThemePalette | null {
	const colors = Object.fromEntries(PALETTE_KEYS.map(key => [key, normalizeHexColor(text(form, `palette_${key}`) ?? '')]));
	if (PALETTE_KEYS.some(key => !colors[key])) return null;
	const source = text(form, 'palette_source') as PaletteSource;
	return { ...colors, source: ['human', 'ready', 'orion', 'old_site'].includes(source) ? source : 'human', ready_key: source === 'ready' ? text(form, 'palette_ready_key') : null };
}

export function parseSiteConfigForm(form: FormData): SiteConfigReplacePayload {
	const siteName = text(form, 'site_name') || 'My Site';
	const font = (role: string) => {
		const value = text(form, `${role}_font`);
		return value === KEEP_SAVED_FONT ? text(form, `saved_${role}_font`) : value;
	};
	const palette = parsePalette(form);
	return {
		identity: { ...parseIdentitySettings(form), site_name: siteName, logo_media_key: text(form, 'logo_media_key'), logo_alt_text: text(form, 'logo_alt_text') || siteName },
		theme: {
			fonts: { primary: font('primary') || 'system-sans', brand: font('brand'), nav: font('nav'), ...(form.has('heading_font') ? {heading: font('heading')} : {}) },
			...(palette ? { colors: { palette } } : {}),
		},
		seo_defaults: { title: text(form, 'default_seo_title'), description: text(form, 'default_seo_description') },
	};
}
