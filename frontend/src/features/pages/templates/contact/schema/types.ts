export type ContactPageHeader = {
	eyebrow: string;
	heading: string;
	intro: string;
};

export type ContactSectionLayout = 'left' | 'center' | 'right';

export type ContactSection = {
	type: 'contact' | 'contact_details';
	layout_variant: ContactSectionLayout;
	show_card_header: boolean;
	email: string;
	phone: string;
	location: string;
};

export type ContactIntroSection = {
	type: 'contact_intro';
	layout_variant: ContactSectionLayout;
	eyebrow: string;
	heading: string;
	body: string;
};

export type ContactFormSection = {
	type: 'contact_form';
	layout_variant: ContactSectionLayout;
	heading: string;
	body: string;
	submit_label: string;
};

export type ContactTemplateSection = ContactSection | ContactIntroSection | ContactFormSection;

export type ContactTemplateContent = {
	show_page_header: boolean;
	page_header: ContactPageHeader;
	sections: ContactTemplateSection[];
};
