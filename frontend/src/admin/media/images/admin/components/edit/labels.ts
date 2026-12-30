// Text for an image's details: labels, sizes, file names and help lines.
import type { AdminMediaImageItem } from '../../../../core/types';

export function uniqueOptions(values: string[], currentValue = ''): string[] {
	const seen = new Set<string>();
	return [...values, currentValue]
		.map((value) => String(value || '').trim())
		.filter(Boolean)
		.filter((value) => {
			if (seen.has(value)) return false;
			seen.add(value);
			return true;
		});
}

export function labelize(value: string): string {
	return value.replace(/[-_]+/g, ' ').replace(/\b\w/g, (char) => char.toUpperCase());
}

export function displayValue(value: string | number | null | undefined): string {
	const str = String(value ?? '').trim();
	return str || '—';
}

export function resolutionLabel(item: AdminMediaImageItem): string {
	const width = Number(item.width || 0);
	const height = Number(item.height || 0);
	return width > 0 && height > 0 ? `${width} x ${height}` : '—';
}

export function thumbnailResolutionLabel(item: AdminMediaImageItem): string {
	const width = Number(item.width || 0);
	const height = Number(item.height || 0);
	if (!item.thumb || item.thumb === item.webp || width <= 0 || height <= 0) return '—';
	if (width <= 400) return `${width} x ${height}`;
	return `about 400 x ${Math.round((height / width) * 400)}`;
}

export function fileName(path: string | null | undefined): string {
	const value = String(path || '').trim();
	return value ? value.split('/').filter(Boolean).pop() || value : '—';
}

export function usedVariantLabel(item: AdminMediaImageItem): string {
	return item.category === 'thumbnail_grid' && item.thumb && item.thumb !== item.webp ? 'Thumbnail' : 'Display image';
}

export function variantHelp(item: AdminMediaImageItem): string {
	if (item.category === 'thumbnail_grid' && item.thumb && item.thumb !== item.webp) {
		return 'This thumbnail grid uses the generated thumbnail variant for faster display. The main image remains the stored source asset here.';
	}
	return 'The main image is the stored display asset. A thumbnail may also be generated for previews or compact section layouts.';
}

export function contextLabel(mediaRole: string | null | undefined): string {
	const role = String(mediaRole || '').trim();
	if (role === 'site_logo') return 'Branding logo asset';
	if (role === 'home_image') return 'Uploaded for Home sections';
	if (role === 'content_image') return 'Uploaded for Content sections';
	if (role === 'contact_image') return 'Uploaded for Contact sections';
	if (role === 'media_image') return 'Gallery/library asset';
	return 'Shared media asset';
}

export function contextHelp(mediaRole: string | null | undefined): string {
	const role = String(mediaRole || '').trim();
	if (role === 'media_image') return 'This is a flexible gallery asset. Collection and category can be edited for Media page filtering.';
	if (role === 'site_logo') return 'This asset belongs to the guided branding/logo workflow. Delete is still managed here in Media.';
	return 'This asset belongs to a guided page section workflow. Collection and category are shown as ownership context; edit the title here when you need a clearer human name.';
}
