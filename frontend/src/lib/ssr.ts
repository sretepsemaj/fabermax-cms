import type { AstroGlobal } from 'astro';

export { loadCmsPages, loadPage } from '../features/pages/public/ssr';
export { loadSiteConfig, loadSiteSettings } from '../features/pages/public/ssr';
export { loadFeaturedImages, loadImage, loadImageByPath, loadImages } from '../features/photos/public/ssr';

export function forwardCookieHeaders(Astro: AstroGlobal): { cookie: string } {
	return {
		cookie: Astro.request.headers.get('cookie') ?? '',
	};
}
