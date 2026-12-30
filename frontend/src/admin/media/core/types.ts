export type MediaDetailDisplayPreset = 'vertical' | 'horizontal' | 'square';

// A media item from the public API (MediaPublicRead): published and not deleted.
export type MediaPublicItem = {
	id: number;
	file_key: string;

	media_type: string;
	media_role: string;
	is_featured: boolean;

	file_path: string;
	thumb_path: string | null;
	mime_type: string | null;
	file_size: number | null;
	width: number | null;
	height: number | null;

	collection: string | null;
	category: string | null;
	slug: string;
	sort_order: number;

	title: string;
	description: string;
	alt_text: string;
	price: string | null;
	size: string | null;
	detail_display_preset: MediaDetailDisplayPreset;

	tags: string[];
	materials: string[];

	created_at: string;
	updated_at: string;
};

// A media item from the admin API (MediaRead): adds editorial and deletion state.
export type MediaItem = MediaPublicItem & {
	status: string;
	is_deleted: boolean;
	deleted_at: string | null;
};

export type MediaPublicResponse = MediaPublicItem[];

export type MediaResponse = MediaItem[];

export type MediaLabelItem = {
	value: string;
	label: string;
	count: number;
	collection: string | null;
};

export type MediaLabels = {
	roles: MediaLabelItem[];
	collections: MediaLabelItem[];
	categories: MediaLabelItem[];
};

export type AdminMediaImageItem = {
	id: number;
	file: string;
	webp: string;
	thumb: string;
	slug?: string | null;
	section?: string | null;
	collection?: string | null;
	category?: string | null;
	canonical_path?: string | null;
	media_role?: string | null;
	width?: number | null;
	height?: number | null;
	mime_type?: string | null;
	updated_at?: string | null;
	title?: string | null;
	description?: string | null;
	alt_text?: string;
	price?: string | null;
	size?: string | null;
	sort_order?: number;
	detail_display_preset?: MediaDetailDisplayPreset;
	tags?: string[];
	materials?: string[];
	is_published?: boolean;
	is_featured?: boolean;
};

export type AdminMediaImagesResponse = AdminMediaImageItem[];

export type AdminContentMediaListItem = {
	id: number;
	file_key: string;
	title: string;
	description: string;
	// What the photo shows, for people who cannot see it: fills a section photo's description.
	alt_text: string;
	webp_path: string;
	thumb_path: string;
	created_at?: string;
	updated_at?: string;
};

export type AdminContentMediaUploadResponse = AdminContentMediaListItem;
