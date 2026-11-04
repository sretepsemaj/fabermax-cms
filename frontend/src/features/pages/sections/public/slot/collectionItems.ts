// The items a collection slot draws: one per piece (the default), or one per
// category, each with the photo of its first piece and leading to its page.
import { normalizeCmsPagePath } from '../../../core/pagePaths';
import type { CmsPage } from '../../../core/types';
import type { ImageMediaViewItem } from '../../../../media/images/core/types';
import type { SlotValues } from './types';

export type CollectionSource = { collection: string; category?: string | null; limit?: number; offset?: number; show?: string };

function shown<T>(items: T[], source: CollectionSource): T[] {
	const offset = source.offset ?? 0;
	return items.slice(offset, offset + (source.limit ?? 6));
}

// The first piece of each category: the photo a category fade shows for it.
export function categoryCovers(pieces: ImageMediaViewItem[]): Set<string> {
	const covers = new Map<string, string>();
	for (const piece of pieces) {
		const category = String(piece.category || '').trim();
		if (category && !covers.has(category)) covers.set(category, piece.file_key);
	}
	return new Set(covers.values());
}

// `skip` leaves out pieces another section of the page already shows (a category
// fade's covers), so two fades never open on the same photo; all of them when
// nothing else would be left.
// pages, when given, name each piece's category as its page does ("Desert landscapes").
export function pieceItems(pieces: ImageMediaViewItem[], source: CollectionSource, skip?: Set<string>, pages: CmsPage[] = []): SlotValues[] {
	const rest = skip?.size ? pieces.filter((piece) => !skip.has(piece.file_key)) : pieces;
	return shown(rest.length > 0 ? rest : pieces, source).map((piece) => ({
		category: piece.category ? categoryPage(source.collection, String(piece.category), pages).title : '',
		details: piece.materials.filter(Boolean).join(', '),
		title: piece.title ?? '',
		price: piece.price ?? '',
		description: piece.description ?? '',
		image: { path: piece.file_path || piece.thumb_path || '', alt: piece.alt_text || piece.title || '', width: piece.width },
		link: piece.public_href ? { label: piece.title ?? '', href: piece.public_href } : null,
	}));
}

function labelize(value: string): string {
	return value.replace(/[-_]+/g, ' ').replace(/\b\w/g, (char) => char.toUpperCase());
}

// The category's own page when the site has one (its title and address), else the
// automatic listing at /<collection>/<category>.
function categoryPage(collection: string, category: string, pages: CmsPage[]): { title: string; href: string } {
	const candidates = [category, category.endsWith('s') ? category.slice(0, -1) : `${category}s`].map((name) => `/${collection}/${name}`);
	const page = pages.find((item) => item.published && candidates.includes(normalizeCmsPagePath(item.path)));
	return page ? { title: page.title || labelize(category), href: normalizeCmsPagePath(page.path) } : { title: labelize(category), href: candidates[0] };
}

export function categoryItems(pieces: ImageMediaViewItem[], source: CollectionSource, pages: CmsPage[]): SlotValues[] {
	const firsts = new Map<string, ImageMediaViewItem>();
	for (const piece of pieces) {
		const category = String(piece.category || '').trim();
		if (category && !firsts.has(category)) firsts.set(category, piece);
	}
	return shown([...firsts.entries()], source).map(([category, piece]) => {
		const page = categoryPage(source.collection, category, pages);
		return {
			title: page.title,
			price: '',
			description: '',
			image: { path: piece.file_path || piece.thumb_path || '', alt: piece.alt_text || page.title, width: piece.width },
			link: { label: page.title, href: page.href },
		};
	});
}
