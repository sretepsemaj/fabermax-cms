export type AssetItem = {
	id: string | null;
	file_key: string;

	asset_type: string;
	asset_role: string;
	status: string;
	is_featured: boolean;

	file_path: string;
	thumb_path: string | null;

	collection: string | null;
	category: string | null;
	slug: string | null;
	sort_order: number | null;

	title: string | null;
	description: string | null;
	price: string | null;

	tags: string[];
	materials: string[];

	is_deleted: boolean;
	deleted_at: string | null;
	created_at: string | null;
	updated_at: string | null;
};

export type AssetsResponse = AssetItem[];

export type AssetLabelItem = {
	value: string;
	label: string;
	count: number;
	collection: string | null;
};

export type AssetLabels = {
	roles: AssetLabelItem[];
	collections: AssetLabelItem[];
	categories: AssetLabelItem[];
};

export type AdminAssetImageItem = {
	id: number | string;
	file: string;
	webp: string;
	thumb: string;
	slug?: string | null;
	section?: string | null;
	collection?: string | null;
	category?: string | null;
	canonical_path?: string | null;
	asset_role?: string | null;
	updated_at?: string | null;
	title?: string | null;
	description?: string | null;
	price?: string | null;
	tags?: string[];
	materials?: string[];
	is_published?: boolean;
	is_featured?: boolean;
};

export type AdminAssetImagesResponse = AdminAssetImageItem[];

export type AdminContentMediaListItem = {
	id: number;
	file_key: string;
	title: string;
	description: string;
	webp_path: string;
	thumb_path: string;
	created_at?: string;
	updated_at?: string;
};

export type AdminContentMediaUploadResponse = AdminContentMediaListItem;
