export type HomeTextAlignment = 'left' | 'center' | 'right';
export type HomeSectionType = 'hero';

export type HomePageHeader = {
	eyebrow: string;
	heading: string;
	intro: string;
};

export type HomeHeroSection = {
	type: 'hero';
	show_card_header: boolean;
	heading: string;
	intro: string;
	layout_variant: HomeTextAlignment;
	image_path: string;
	primary_label: string;
	primary_url: string;
	secondary_label: string;
	secondary_url: string;
};

export type HomeTemplateSection = HomeHeroSection;

export type HomeTemplateContent = {
	show_page_header: boolean;
	page_header: HomePageHeader;
	sections: HomeTemplateSection[];
};
