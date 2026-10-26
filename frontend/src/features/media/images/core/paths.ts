import { fromSitePath, withBasePath } from '../../../../lib/publicPath';
import { artworkRoute } from '../../core/publicRoutes';
import type { MediaPublicItem } from '../../core/types';

const IMAGE_MEDIA_PREFIX = '/media/media/images/';

function safeSegment(value: string): string {
	return encodeURIComponent(value.trim());
}

function isAbsoluteUrl(value: string): boolean {
	return /^(?:[a-z][a-z0-9+.-]*:|\/\/|#|\?)/i.test(value);
}

function normalizeImageMediaPath(path: string): string {
	const value = String(path || '').trim();
	if (!value) return '';
	if (isAbsoluteUrl(value)) return value;
	if (value.startsWith('/')) return value;
	if (value.startsWith('media/media/images/')) return `/${value}`;
	if (value.startsWith('media/images/')) return `/media/${value}`;
	return `${IMAGE_MEDIA_PREFIX}${value.replace(/^\/+/, '')}`;
}

export function imageMediaPublicHref(
	item: MediaPublicItem,
): string | null {
	const route = artworkRoute(item);
	if (!route) return null;
	const { collection, category, slug } = route;
	return fromSitePath(`/${safeSegment(collection)}/${safeSegment(category)}/${safeSegment(slug)}`);
}

export function resolvePreviewSrc(path: string): string {
	return withBasePath(normalizeImageMediaPath(path));
}

export function resolveCmsImageSrc(path: string): string {
	return withBasePath(normalizeImageMediaPath(path));
}
