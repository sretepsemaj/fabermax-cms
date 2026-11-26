import type { MediaDetailDisplayPreset, MediaPublicItem } from '../../core/types';

export type ImageMediaViewItem = {
	file_key: string;
	title: string | null;
	description: string | null;
	alt_text: string;
	price: string | null;
	size: string | null;
	detail_display_preset: MediaDetailDisplayPreset;
	collection: string | null;
	category: string | null;
	slug: string | null;
	file_path: string;
	thumb_path: string | null;
	/** The stored width, for the picture's srcset. */
	width: number | null;
	public_href: string | null;
	tags: string[];
	materials: string[];
};

export type ImageMediaSourceItem = MediaPublicItem & { media_type: 'image' | string };

export type ImageMediaItem = {
	id: number;
	file: string;
	webp: string;
	thumb: string;
	/** The stored width, for the picture's srcset. */
	width?: number | null;
	slug?: string | null;
	section?: string | null;
	collection?: string | null;
	category?: string | null;
	canonical_path?: string | null;
	updated_at?: string | null;
	title?: string | null;
	description?: string | null;
	alt_text?: string;
	price?: string | null;
	size?: string | null;
	detail_display_preset?: MediaDetailDisplayPreset;
	tags?: string[];
	materials?: string[];
	is_featured?: boolean;
};

export type ImageMediaResponse = ImageMediaItem[];
