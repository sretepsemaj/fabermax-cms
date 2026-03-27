export type NavItem = {
	key: string;
	enabled: boolean;
	label: string;
	href: string;
};

export type SiteConfig = {
	siteName: string;
	logoPath: string;
	navItems: NavItem[];
};

export type SitePage = {
	id: number;
	path: string;
	title: string;
	template: string;
	body: string;
	sortOrder: number;
	isPublished: boolean;
};

export type ImageItem = {
	id: string;
	file: string;
	webp: string;
	thumb: string;
	slug?: string | null;
	canonicalPath?: string | null;
	section?: string | null;
	category?: string | null;
	updatedAt?: string | null;
	title?: string | null;
	description?: string | null;
	price?: string | null;
	tags?: string[];
	materials?: string[];
	isPublished?: boolean;
	isFeatured?: boolean;
};

export type ImagesResponse = ImageItem[];

export type UploadImageOptions = {
	file: File;
	title?: string;
	description?: string;
	price?: string;
	category?: string;
	tags?: string;
	materials?: string;
	isPublished?: boolean;
	isFeatured?: boolean;
};

export type ContactToggleValue = {
	enabled: boolean;
	value: string;
};

export type ContactLabeledValue = {
	enabled: boolean;
	label: string;
	value: string;
};

export type ContactPhone = {
	enabled: boolean;
	label: string;
	display: string;
	tel: string;
};

export type ContactAddress = {
	enabled: boolean;
	label: string;
	line1: string;
	line2: string;
	city: string;
	state: string;
	zip: string;
	country: string;
};

export type ContactWeeklyHours = {
	mon: string;
	tue: string;
	wed: string;
	thu: string;
	fri: string;
	sat: string;
	sun: string;
};

export type ContactHours = {
	enabled: boolean;
	label: string;
	weekly: ContactWeeklyHours;
};

export type ContactSocialLink = {
	enabled: boolean;
	platform: string;
	label: string;
	url: string;
};

export type ContactOptions = {
	showMapLink: boolean;
	showContactForm: boolean;
};

export type ContactConfig = {
	intro: ContactToggleValue;
	name: ContactLabeledValue;
	email: ContactLabeledValue;
	phone: ContactPhone;
	address: ContactAddress;
	hours: ContactHours;
	socialLinks: ContactSocialLink[];
	options: ContactOptions;
};

export type StoryItem = {
	id: string;
	title: string;
	body: string;
	materialNote: string;
	imageFile: string;
};

export type StoryResponse = StoryItem[];

export type AboutHero = {
	enabled: boolean;
	title: string;
	subtitle: string;
};

export type AboutSection = {
	enabled: boolean;
	title: string;
	body: string;
};

export type AboutLink = {
	enabled: boolean;
	label: string;
	url: string;
};

export type AboutPerson = {
	id: string;
	enabled: boolean;
	name: string;
	role: string;
	portraitImageFile: string;
	bio: string;
	sections: AboutSection[];
	links: AboutLink[];
};

export type AboutConfig = {
	hero: AboutHero;
	people: AboutPerson[];
};