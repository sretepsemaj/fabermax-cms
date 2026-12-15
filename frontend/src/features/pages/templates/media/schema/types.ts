export type ImagePageHeader = {
	eyebrow: string;
	heading: string;
	intro: string;
	links?: { label: string; href: string }[];
};

export type ImageSourceMode = 'all' | 'filtered';
export type ImageGalleryLayout = 'grid' | 'drawer' | 'flow';

export type ImageGallerySource = {
	mode: ImageSourceMode;
	media_role: string;
	collection: string;
};

export type ImageGalleryDisplay = {
	layout_variant: ImageGalleryLayout;
	show_title: boolean;
	show_description: boolean;
	show_price: boolean;
	show_collection: boolean;
	show_materials: boolean;
};

// The section action shape (see sections/core/types.ts PageSectionAction).
export type ImageGalleryLink = {
	label: string;
	target_type: 'cms_page' | 'external_url';
	page_id: number | null;
	href: string;
};

export type ImageTemplateContent = {
	opens_as?: 'gallery' | 'grid';
	show_page_header: boolean;
	page_header: ImagePageHeader;
	source: ImageGallerySource;
	display: ImageGalleryDisplay;
	links: ImageGalleryLink[];
};
