export type ImageItem = {
	id: string;
	file: string;
	webp: string;
	thumb: string;
	slug?: string | null;
	canonical_path?: string | null;
	collection?: string | null;
	category?: string | null;
	updated_at?: string | null;
	title?: string | null;
	description?: string | null;
	price?: string | null;
	tags?: string[];
	materials?: string[];
	is_published?: boolean;
	is_featured?: boolean;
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
	is_published?: boolean;
	is_featured?: boolean;
};