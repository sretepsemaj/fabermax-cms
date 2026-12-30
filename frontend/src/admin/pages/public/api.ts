import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';

import { getExportPages, isExportSnapshotMode } from '../../publish/data';
import { normalizeCmsPage } from '../core/normalize';
import type { CmsPage } from '../core/types';

/** Ordinary Picture First SSR may request a content-free draft-address marker. */
export async function getCmsPages(options: BaseOptions & { pictureFirstAddress?: { host: string; path: string } } = {}): Promise<CmsPage[]> {
	if (isExportSnapshotMode()) return getExportPages();
	if (options.pictureFirstAddress) {
		if (!import.meta.env.SSR || !options.apiBaseUrl) throw Error('Picture First pages require SSR');
		const { pictureFirstPages } = await import('./pictureFirstPages');
		return pictureFirstPages(options.apiBaseUrl, options.pictureFirstAddress.host, options.pictureFirstAddress.path);
	}

	const data = await apiFetch<{ items?: unknown[] }>('/public/v1/pages', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map((item) => normalizeCmsPage(item)) : [];
}
