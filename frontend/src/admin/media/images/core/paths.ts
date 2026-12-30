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

// The small copy every stored photo has: …/webp/name.webp is …/thumbs/name-thumb.webp.
// '' for a path that is not a stored photo.
export function thumbnailPathFor(path: string): string {
	const match = /^(.*)\/webp\/([^/]+)\.webp$/.exec(String(path || '').trim());
	return match ? `${match[1]}/thumbs/${match[2]}-thumb.webp` : '';
}

// Shows a photo in a small place from its small copy, so the browser does not shrink a
// full-size photo there (Safari does that while scrolling); the photo itself if there is none.
export function showThumbnail(img: HTMLImageElement, path: string): void {
	const full = resolvePreviewSrc(path);
	const small = thumbnailPathFor(path);
	img.decoding = 'async';
	img.onerror = small ? () => {
		img.onerror = null;
		img.src = full;
	} : null;
	img.src = small ? resolvePreviewSrc(small) : full;
}
