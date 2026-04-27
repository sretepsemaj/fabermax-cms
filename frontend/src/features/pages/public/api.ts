import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';

import { normalizeCmsPage } from '../core/normalize';
import { normalizeCmsPagePath } from '../core/pagePaths';
import type { CmsPage } from '../core/types';

import { normalizeSiteSettings } from '../../site/core/normalize';
import type { SiteSettings } from '../../site/core/types';

import type { NavItem } from '../../headerNav/core/types';
import type { HeaderNavSettings } from '../../headerNav/core/types';
import { normalizeHeaderNavSettings } from '../../headerNav/core/normalize';

import { deriveNavItemsFromCmsPages } from './deriveNavItems';

export async function getCmsPages(options: BaseOptions = {}): Promise<CmsPage[]> {
	const data = await apiFetch<unknown[]>('/content/pages', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data) ? data.map((item) => normalizeCmsPage(item)) : [];
}

export async function getCmsPageByPath(path: string, options: BaseOptions = {}): Promise<CmsPage> {
	const qs = `?path=${encodeURIComponent(normalizeCmsPagePath(path))}`;
	const data = await apiFetch<unknown>(`/content/pages/by-path${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeCmsPage(data);
}

export async function getSiteSettings(options: BaseOptions = {}): Promise<SiteSettings> {
	const data = await apiFetch<unknown>('/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeSiteSettings(data);
}

function getDefaultHeaderNavSettings(): HeaderNavSettings {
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

export async function getSiteConfig(
	options: BaseOptions = {},
): Promise<{ site: SiteSettings; headerNav: HeaderNavSettings; navItems: NavItem[] }> {
	const site = await getSiteSettings(options);

	let headerNav: HeaderNavSettings;
	try {
		const data = await apiFetch<unknown>('/content/header-nav', {
			apiBaseUrl: options.apiBaseUrl,
			headers: options.headers,
		});
		headerNav = normalizeHeaderNavSettings(data);
	} catch (error) {
		const apiBaseUrl = options.apiBaseUrl;
		const endpoint = '/content/header-nav';
		const requestedUrl = `${String(apiBaseUrl || '').replace(/\/+$/, '')}${endpoint}`;
		const maybeStatus =
			error && typeof error === 'object' && 'status' in error ? (error as { status?: unknown }).status : undefined;
		const maybeDetail =
			error && typeof error === 'object' && 'detail' in error ? (error as { detail?: unknown }).detail : undefined;

		console.error('[public header-nav] fetch failed', {
			apiBaseUrl,
			endpoint,
			requestedUrl,
			status: maybeStatus,
			detail: maybeDetail,
			error,
		});

		headerNav = getDefaultHeaderNavSettings();
	}

	let navItems: NavItem[] = [];
	try {
		const pages = await getCmsPages(options);
		navItems = deriveNavItemsFromCmsPages(pages);
	} catch {
		navItems = [];
	}

	return { site, headerNav, navItems };
}