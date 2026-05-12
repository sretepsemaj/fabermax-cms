export type ContactLayoutVariant = 'stacked' | 'split';

export type ContactTemplateContent = {
	heading: string;
	body: string;
	email: string;
	phone: string;
	address: string;
	layout_variant: ContactLayoutVariant;
};
