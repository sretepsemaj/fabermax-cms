import { normalizeCmsPagePath } from '../../pages/core/pagePaths';
import type { CmsPage } from '../../pages/core/types';
import { mediaCollectionKeyFromPath } from './collections';
import type { MediaPublicItem } from './types';

type ArtworkRouteSource = Pick<MediaPublicItem,
	'media_type' | 'media_role' | 'collection' | 'category' | 'slug'>;

// Public media is already published and not deleted (the public API and the
// export snapshot filter it). Asset inclusion is separate: logos and section
// images remain in the snapshot.
export function artworkRoute(item: ArtworkRouteSource): { collection: string; category: string; slug: string } | null {
	if (item.media_type !== 'image' || item.media_role !== 'media_image') {
		return null;
	}
	const collection = String(item.collection || '').trim();
	const category = String(item.category || '').trim();
	const slug = String(item.slug || '').trim();
	return collection && category && slug ? { collection, category, slug } : null;
}

// Return a site-relative path, not a deployment-prefixed URL.
export function collectionPagePath(collection: string, pages: CmsPage[]): string {
	const published = pages.filter((page) => page.published);
	const directPath = `/${collection}`;
	if (published.some((page) => normalizeCmsPagePath(page.path) === directPath)) return directPath;
	const gallery = published.find((page) => page.template === 'media' && mediaCollectionKeyFromPath(page.path) === collection);
	return gallery ? normalizeCmsPagePath(gallery.path) : '/';
}
