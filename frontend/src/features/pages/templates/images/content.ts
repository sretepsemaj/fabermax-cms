import type {
	ImageTemplateContent,
	ImageTemplateLayout,
	ImageTemplateSort,
	ImageTemplateSourceMode,
} from './types';

const SOURCE_MODES: ImageTemplateSourceMode[] = ['all', 'collection', 'category', 'featured'];
const LAYOUTS: ImageTemplateLayout[] = ['grid', 'masonry', 'list', 'featured-grid'];
const SORTS: ImageTemplateSort[] = ['sort_order', 'newest', 'title'];

export const DEFAULT_IMAGE_TEMPLATE_CONTENT: ImageTemplateContent = {
	heading: '',
	intro: '',
	source: {
		mode: 'all',
		asset_role: 'gallery_image',
		collection: '',
		category: '',
		featured: false,
	},
	display: {
		layout: 'grid',
		columns: 3,
		show_filters: true,
		show_title: true,
		show_description: false,
		show_price: false,
	},
	sort: 'sort_order',
	limit: 24,
};

function asObject(value: unknown): Record<string, unknown> {
	return value && typeof value === 'object' && !Array.isArray(value)
		? (value as Record<string, unknown>)
		: {};
}

function asString(value: unknown, fallback = ''): string {
	if (value == null) return fallback;
	return String(value).trim();
}

function asBool(value: unknown, fallback = false): boolean {
	if (typeof value === 'boolean') return value;
	if (value == null) return fallback;
	return ['1', 'true', 'yes', 'on'].includes(String(value).trim().toLowerCase());
}

function asInt(value: unknown, fallback: number, min: number, max: number): number {
	const parsed = Number(value);
	const next = Number.isFinite(parsed) ? Math.trunc(parsed) : fallback;
	return Math.max(min, Math.min(max, next));
}

function choice<T extends string>(value: unknown, allowed: T[], fallback: T): T {
	const next = asString(value);
	return allowed.includes(next as T) ? (next as T) : fallback;
}

export function normalizeImageTemplateContent(value: unknown): ImageTemplateContent {
	const raw = asObject(value);
	const source = asObject(raw.source);
	const display = asObject(raw.display);

	return {
		heading: asString(raw.heading),
		intro: asString(raw.intro),
		source: {
			mode: choice(source.mode, SOURCE_MODES, DEFAULT_IMAGE_TEMPLATE_CONTENT.source.mode),
			asset_role: asString(source.asset_role, DEFAULT_IMAGE_TEMPLATE_CONTENT.source.asset_role) || DEFAULT_IMAGE_TEMPLATE_CONTENT.source.asset_role,
			collection: asString(source.collection),
			category: asString(source.category),
			featured: asBool(source.featured, DEFAULT_IMAGE_TEMPLATE_CONTENT.source.featured),
		},
		display: {
			layout: choice(display.layout, LAYOUTS, DEFAULT_IMAGE_TEMPLATE_CONTENT.display.layout),
			columns: asInt(
				display.columns,
				DEFAULT_IMAGE_TEMPLATE_CONTENT.display.columns,
				2,
				4,
			) as 2 | 3 | 4,
			show_filters: asBool(display.show_filters, DEFAULT_IMAGE_TEMPLATE_CONTENT.display.show_filters),
			show_title: asBool(display.show_title, DEFAULT_IMAGE_TEMPLATE_CONTENT.display.show_title),
			show_description: asBool(display.show_description, DEFAULT_IMAGE_TEMPLATE_CONTENT.display.show_description),
			show_price: asBool(display.show_price, DEFAULT_IMAGE_TEMPLATE_CONTENT.display.show_price),
		},
		sort: choice(raw.sort, SORTS, DEFAULT_IMAGE_TEMPLATE_CONTENT.sort),
		limit: asInt(raw.limit, DEFAULT_IMAGE_TEMPLATE_CONTENT.limit, 1, 100),
	};
}
