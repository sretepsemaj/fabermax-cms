export function resolvePreviewSrc(path: string): string {
	const value = String(path || '').trim();
	if (!value) return '';
	if (value.startsWith('http://') || value.startsWith('https://')) return value;
	if (value.startsWith('/')) return value;
	return `/${value}`;
}

export function resolveCmsImageSrc(path: string): string {
	const value = String(path || '').trim();
	if (!value) return '';

	if (value.startsWith('http://') || value.startsWith('https://')) return value;
	if (value.startsWith('/')) return value;

	if (value.startsWith('media/')) return `/${value}`;
	if (value.startsWith('webp/')) return `/media/${value}`;
	if (value.startsWith('thumb/')) return `/media/${value}`;

	return `/media/${value}`;
}
