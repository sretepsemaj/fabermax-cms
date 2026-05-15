export type ContactPageHeader = {
	eyebrow: string;
	heading: string;
	intro: string;
};

export type ContactSectionLayout = 'left' | 'center' | 'right';

export type ContactSection = {
	type: 'contact';
	layout_variant: ContactSectionLayout;
	show_card_header: boolean;
	email: string;
	phone: string;
	location: string;
};

export type ContactTemplateContent = {
	show_page_header: boolean;
	page_header: ContactPageHeader;
	sections: ContactSection[];
};
