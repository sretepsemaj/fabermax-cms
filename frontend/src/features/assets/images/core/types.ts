import type { AssetItem } from '../../core/types';

export type ImageAssetViewItem = {
	file_key: string;
	title: string | null;
	description: string | null;
	price: string | null;
	collection: string | null;
	category: string | null;
	slug: string | null;
	file_path: string;
	thumb_path: string | null;
	public_href: string | null;
	tags: string[];
	materials: string[];
};

export type ImageAssetSourceItem = AssetItem & { asset_type: 'image' | string };
