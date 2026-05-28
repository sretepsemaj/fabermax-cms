import { asBoolean, asNumber, asObject, asString } from '../../../lib/normalize';
import type { AssetItem } from './types';

function asNullableString(value: unknown): string | null {
	const str = asString(value);
	return str ? str : null;
}

function asStringArray(value: unknown): string[] {
	if (!Array.isArray(value)) return [];
	return value.map((item) => asString(item)).filter(Boolean);
}

export function normalizeAssetItem(input: unknown): AssetItem {
	const data = asObject(input);

	return {
		id: asNullableString(data.id),
		file_key: asString(data.file_key),

		asset_type: asString(data.asset_type) || 'image',
		asset_role: asString(data.asset_role) || 'inventory_image',
		status: asString(data.status) || 'draft',
		is_featured: asBoolean(data.is_featured, false),

		file_path: asString(data.file_path),
		thumb_path: asNullableString(data.thumb_path),

		collection: asNullableString(data.collection),
		category: asNullableString(data.category),
		slug: asNullableString(data.slug),
		sort_order: asNumber(data.sort_order),

		title: asNullableString(data.title),
		description: asNullableString(data.description),
		price: asNullableString(data.price),

		tags: asStringArray(data.tags),
		materials: asStringArray(data.materials),

		is_deleted: asBoolean(data.is_deleted, false),
		deleted_at: asNullableString(data.deleted_at),
		created_at: asNullableString(data.created_at),
		updated_at: asNullableString(data.updated_at),
	};
}
