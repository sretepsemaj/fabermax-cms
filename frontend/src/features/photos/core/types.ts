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
