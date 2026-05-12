export type HomeTextAlignment = 'left' | 'center' | 'right';

export type HomeTemplateContent = {
	eyebrow: string;
	heading: string;
	intro: string;
	text_alignment: HomeTextAlignment;
	primary_label: string;
	primary_url: string;
	secondary_label: string;
	secondary_url: string;
};
