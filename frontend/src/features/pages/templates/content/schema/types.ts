export type ContentPageHeader = {
	eyebrow: string;
	heading: string;
	intro: string;
};

export type ContentSectionLayout = 'centered' | 'image-left' | 'image-right';

export type ContentSection = {
	type: 'content';
	layout_variant: ContentSectionLayout;
	show_card_header: boolean;
	heading: string;
	intro: string;
	body: string;
	image_path: string;
	primary_label: string;
	primary_url: string;
};

export type ContentTemplateContent = {
	show_page_header: boolean;
	page_header: ContentPageHeader;
	sections: ContentSection[];
};
