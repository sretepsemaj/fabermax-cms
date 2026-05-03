import type { AssetItem } from './types';

export function assetImageSrc(item: Pick<AssetItem, 'file_path' | 'thumb_path'>): string {
	return String(item.thumb_path || item.file_path || '').trim();
}
