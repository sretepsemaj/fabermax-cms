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
