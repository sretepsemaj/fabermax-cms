import {
	getExportMediaCategoryRoutes,
	getExportMediaDetailRoutes,
	getExportPublicPagePaths,
	isExportSnapshotMode,
} from './data';

type CategoryParams = { collection: string; category: string };

// A two-segment page such as /jewelry/necklaces belongs to the
// [collection]/[category] route, which renders it in place of the listing.
function categoryParamsFromPagePath(path: string): CategoryParams | null {
	const segments = path.split('/').filter(Boolean);
	return segments.length === 2 ? { collection: segments[0], category: segments[1] } : null;
}

export function getExportPageStaticPaths(): Array<{ params: { path: string } }> {
	if (!isExportSnapshotMode()) return [];
	return getExportPublicPagePaths()
		.filter((path) => !categoryParamsFromPagePath(path))
		.map((path) => ({
			params: { path: path.replace(/^\/+/, '') },
		}));
}

export function getExportMediaCategoryStaticPaths(): Array<{ params: CategoryParams }> {
	if (!isExportSnapshotMode()) return [];
	const pageRoutes = getExportPublicPagePaths().flatMap((path) => categoryParamsFromPagePath(path) ?? []);
	const seen = new Set<string>();
	return [...pageRoutes, ...getExportMediaCategoryRoutes()]
		.filter((route) => {
			const key = `${route.collection}/${route.category}`;
			if (seen.has(key)) return false;
			seen.add(key);
			return true;
		})
		.map((route) => ({ params: route }));
}

export function getExportMediaDetailStaticPaths(): Array<{ params: { collection: string; category: string; slug: string } }> {
	if (!isExportSnapshotMode()) return [];
	return getExportMediaDetailRoutes().map((route) => ({ params: route }));
}
