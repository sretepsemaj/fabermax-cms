import { asBoolean, asNumber, asObject, asString } from '../../../lib/normalize';
import type { MediaDetailDisplayPreset, MediaItem, MediaPublicItem } from './types';

function asNullableString(value: unknown): string | null {
	const str = asString(value);
	return str ? str : null;
}

function asStringArray(value: unknown): string[] {
	if (!Array.isArray(value)) return [];
	return value.map((item) => asString(item)).filter(Boolean);
}

function asDetailDisplayPreset(value: unknown): MediaDetailDisplayPreset {
	const preset = asString(value);
	return preset === 'vertical' || preset === 'horizontal' ? preset : 'square';
}

export function normalizeMediaPublicItem(input: unknown): MediaPublicItem {
	const data = asObject(input);

	return {
		id: asNumber(data.id) ?? 0,
		file_key: asString(data.file_key),

		media_type: asString(data.media_type),
		media_role: asString(data.media_role),
		is_featured: asBoolean(data.is_featured, false),

		file_path: asString(data.file_path),
		thumb_path: asNullableString(data.thumb_path),
		mime_type: asNullableString(data.mime_type),
		file_size: asNumber(data.file_size),
		width: asNumber(data.width),
		height: asNumber(data.height),

		collection: asNullableString(data.collection),
		category: asNullableString(data.category),
		slug: asString(data.slug),
		sort_order: asNumber(data.sort_order) ?? 0,

		title: asString(data.title),
		description: asString(data.description),
		alt_text: asString(data.alt_text),
		price: asNullableString(data.price),
		// @clause MED-SIZE-1
		size: asNullableString(data.size),
		detail_display_preset: asDetailDisplayPreset(data.detail_display_preset),

		tags: asStringArray(data.tags),
		materials: asStringArray(data.materials),

		created_at: asString(data.created_at),
		updated_at: asString(data.updated_at),
	};
}

export function normalizeMediaItem(input: unknown): MediaItem {
	const data = asObject(input);

	return {
		...normalizeMediaPublicItem(data),
		status: asString(data.status),
		is_deleted: asBoolean(data.is_deleted, false),
		deleted_at: asNullableString(data.deleted_at),
	};
}
