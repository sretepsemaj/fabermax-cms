export type ImageTemplateSourceMode = 'all' | 'collection' | 'category' | 'featured';
export type ImageTemplateLayout = 'grid' | 'masonry' | 'list' | 'featured-grid';
export type ImageTemplateSort = 'sort_order' | 'newest' | 'title';

export type ImageTemplateContent = {
	heading: string;
	intro: string;
	source: {
		mode: ImageTemplateSourceMode;
		asset_role: string;
		collection: string;
		category: string;
		featured: boolean;
	};
	display: {
		layout: ImageTemplateLayout;
		columns: 2 | 3 | 4;
		show_filters: boolean;
		show_title: boolean;
		show_description: boolean;
		show_price: boolean;
	};
	sort: ImageTemplateSort;
	limit: number;
};
