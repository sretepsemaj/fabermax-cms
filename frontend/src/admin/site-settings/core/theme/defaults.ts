import type { ResolvedSiteTheme } from '../types';
import { siteFontOptionForKey, DEFAULT_SITE_FONT_KEY } from './fonts';
import { DEFAULT_THEME_SCALE } from '../../../../components/tokens/scale';

const defaultFontStack = siteFontOptionForKey(DEFAULT_SITE_FONT_KEY).stack;

export const DEFAULT_SITE_THEME: ResolvedSiteTheme = {
	fonts: {
		primary: defaultFontStack,
		brand: defaultFontStack,
		nav: defaultFontStack,
		heading: defaultFontStack,
	},
	colors: {
		page: {
			bg: '#fafaf7',
			panel: '#f1f0ea',
			text: '#16181d',
			text_muted: '#5b6170',
			border: '#e3e1d9',
		},
		header: {
			bg: '#fafaf7',
			text: '#16181d',
			border: '#e3e1d9',
			accent: '',
		},
		footer: {
			bg: '#16181d',
			text: '#e9e7e1',
			border: '#2a2d35',
		},
		button: {
			bg: '#1e40af',
			bg_hover: '#1e3a8a',
			text: '#ffffff',
			text_hover: '#ffffff',
		},
	},
	layout: {
		container_width: '72rem',
		content_width: '48rem',
	},
	radius: {
		card: '1rem',
		button: '0.5rem',
		input: '6px',
	},
	scale: { ...DEFAULT_THEME_SCALE },
};
