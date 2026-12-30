// Admin home's tiles, in the order a site is built: what kind of business it is, its feel,
// its photos, its pages, then header, footer and publishing. Each tile has one live line
// and a tick once that step is done; together they are the getting-started list.
import type { ExportRun } from '../publish/admin/api';
import { runStatusLabel, runWhen } from '../publish/admin/publishState';
import type { FooterSettings } from '../footer/core/types';
import type { MediaItem } from '../media/core/types';
import { siteProfileTypeLabel, siteProfileTypeLabelKey } from '../orion/core/workflow/site-profile';
import type { CmsPage } from '../pages/core/types';
import { resolveSiteTheme } from '../site-settings/core/theme';
import type { SiteConfig } from '../site-settings/core/types';
import type { SiteProfile } from '../site-profile/core/types';

type T = (key: string, fallback: string) => string;

export type HomeTile = {
	key: string;
	title: string;
	href: string;
	line: string;
	done: boolean;
	// Site settings shows its colors as dots before its line.
	dots?: string[];
};

export type HomeTileInput = {
	profile: SiteProfile | null;
	site: SiteConfig | null;
	media: MediaItem[];
	pages: CmsPage[];
	footer: FooterSettings | null;
	latestRun: ExportRun | null;
};

const plural = (count: number, word: string) => `${count} ${word}${count === 1 ? '' : 's'}`;

function profileTile(profile: SiteProfile | null, t: T): HomeTile {
	const metadata = profile?.metadata ?? {};
	const typeKey = typeof metadata.site_profile_type_key === 'string' ? metadata.site_profile_type_key
		: typeof metadata.starter_category_key === 'string' ? metadata.starter_category_key : '';
	const typeLabel = siteProfileTypeLabel(typeKey);
	return {
		key: 'site-profile',
		title: t('admin.index.site_profile.title', 'Site profile'),
		href: '/admin/site-profile',
		line: typeLabel ? t(siteProfileTypeLabelKey(typeKey), typeLabel) : t('admin.index.tiles.profile_empty', 'Choose what kind of site this is'),
		done: Boolean(typeLabel),
	};
}

function settingsTile(site: SiteConfig | null, t: T): HomeTile {
	const theme = resolveSiteTheme(site?.theme ?? {});
	const motion = theme.scale.motion;
	return {
		key: 'site',
		title: t('admin.index.site.title', 'Site settings'),
		href: '/admin/site',
		line: `${motion.charAt(0).toUpperCase()}${motion.slice(1)} ${t('admin.index.tiles.motion', 'motion')}`,
		done: Boolean(site?.identity.site_name?.trim()),
		dots: [theme.colors.header.bg, theme.colors.page.bg, theme.colors.page.text, theme.colors.button.bg, theme.colors.footer.bg],
	};
}

/** @clause DES-ORG-3 */
export function homeTiles(input: HomeTileInput, t: T): HomeTile[] {
	const { profile, site, media, pages, footer, latestRun } = input;
	const drafts = pages.filter((page) => !page.published).length;
	const inMenu = pages.filter((page) => page.published && page.show_in_nav).length;
	const published = latestRun?.status === 'published' || latestRun?.status === 'unchanged';
	return [
		profileTile(profile, t),
		settingsTile(site, t),
		{
			key: 'media',
			title: t('admin.index.media.title', 'Media'),
			href: '/admin/media/images',
			line: media.length ? plural(media.length, 'photo') : t('admin.index.tiles.media_empty', 'No photos yet'),
			done: media.length > 0,
		},
		{
			key: 'pages',
			title: t('admin.index.pages.title', 'Pages'),
			href: '/admin/pages',
			line: [plural(pages.length, 'page'), drafts ? plural(drafts, 'draft') : ''].filter(Boolean).join(' · '),
			done: pages.some((page) => page.published),
		},
		{
			key: 'header',
			title: t('admin.index.navigation.title', 'Header'),
			href: '/admin/headerNav',
			line: inMenu ? `${plural(inMenu, 'page')} in the menu` : t('admin.index.tiles.menu_empty', 'No pages in the menu yet'),
			done: inMenu > 0,
		},
		{
			key: 'footer',
			title: t('admin.index.footer.title', 'Footer'),
			href: '/admin/footer',
			line: footer ? (footer.enabled ? t('admin.index.tiles.footer_on', 'Shown on every page') : t('admin.index.tiles.footer_off', 'Hidden')) : '',
			done: Boolean(footer?.enabled),
		},
		{
			key: 'publish',
			title: t('admin.index.export.title', 'Publish'),
			href: '/admin/export',
			line: latestRun ? `${runStatusLabel(latestRun.status, t)} · ${runWhen(latestRun.created_at)}` : t('admin.index.tiles.publish_empty', 'Not built yet'),
			done: published,
		},
	];
}
