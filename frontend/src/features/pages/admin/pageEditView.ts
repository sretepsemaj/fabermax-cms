import { getCmsPathReasonForTemplate, normalizeCmsPagePath } from '../core/pagePaths';
import type { CmsPage, CmsPageTemplateMetadata } from '../core/types';

/** @clause DES-ADM-2 */
export function getAdminPageEditView(input: {
	page: CmsPage;
	templateMeta: CmsPageTemplateMetadata;
}): {
	templateLabel: string;
	selectedContent: Record<string, unknown>;
	viewHref: string;
	normalizedPath: string;
	reservedPathReason: string | null;
} {
	const { page, templateMeta } = input;
	const templateLabel = templateMeta.label || page.template;

	const selectedContent =
		page.content && typeof page.content === 'object' && !Array.isArray(page.content)
			? (page.content as Record<string, unknown>)
			: {};

	const normalizedPath = normalizeCmsPagePath(page.path);
	const reservedPathReason = getCmsPathReasonForTemplate(normalizedPath, page.template);

	// A CMS path is a pathname, not a URL. Keep existing percent escapes intact
	// and quote delimiters so the heading action always stays on this site.
	const publicPath = '/' + page.path.replace(/^\/+/, '').replace(/[\\?#\t\n\r]/g, encodeURIComponent);
	return {
		viewHref: page.published ? publicPath : `/admin/preview?id=${encodeURIComponent(page.id)}`,
		templateLabel,
		selectedContent,
		normalizedPath,
		reservedPathReason,
	};
}
