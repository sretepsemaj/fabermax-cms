import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';

import { normalizeHeaderNavSettings } from '../core/normalize';
import type { HeaderNavSettings } from '../core/types';

export function getDefaultHeaderNavSettings(): HeaderNavSettings {
	return {
		id: 1,

		layout_preset: 'logo-site-inline-split',
		sticky: false,
		header_height: 'standard',
		content_width: 'site',
		text_direction: 'ltr',

		show_site_name_with_logo: true,
		brand_font_size: 'md',
		brand_font_weight: 'semibold',
		brand_letter_spacing: 'normal',
		brand_font_color: null,
		brand_gap: 'normal',
		brand_max_logo_height: 'md',

		background_color: null,

		nav_font_family: null,
		nav_font_size: 'md',
		nav_font_weight: 'normal',
		nav_text_transform: 'none',
		nav_letter_spacing: 'normal',
		link_spacing: 'normal',
		nav_font_color: null,
		nav_hover_color: null,

		show_bottom_border: false,
		border_color: null,
		border_thickness: 'thin',

		updated_at: undefined,
	};
}

export async function getHeaderNavSettings(options: BaseOptions = {}): Promise<HeaderNavSettings> {
	const data = await apiFetch<unknown>('/public/v1/header-nav', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeHeaderNavSettings(data);
}
