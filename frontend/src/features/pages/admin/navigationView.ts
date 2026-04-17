import type { CmsPage } from '../core/types';

export type BuildAdminNavigationViewArgs = {
	url: URL;
	pages: CmsPage[];
};

export type AdminNavigationView = {
	flash: {
		errorMessage?: string;
		successMessage?: string;
		createdPageId: number | null;
		createdPageIdValid: boolean;
	};
	summary: {
		pageCount: number;
		navPageCount: number;
	};
	navPages: CmsPage[];
	availablePages: CmsPage[];
	nextNavOrder: number;
};

function asNonEmptyString(v: unknown): string | undefined {
	if (typeof v !== 'string') return undefined;
	const s = v.trim();
	return s.length ? s : undefined;
}

function isNavPage(page: CmsPage): boolean {
	return Boolean(page && page.showInNav === true);
}

function navSort(a: CmsPage, b: CmsPage): number {
	const aOrder = typeof a.navOrder === 'number' ? a.navOrder : Number.MAX_SAFE_INTEGER;
	const bOrder = typeof b.navOrder === 'number' ? b.navOrder : Number.MAX_SAFE_INTEGER;
	if (aOrder !== bOrder) return aOrder - bOrder;
	return String(a.path || '').localeCompare(String(b.path || ''));
}

export function buildAdminNavigationView({ url, pages }: BuildAdminNavigationViewArgs): AdminNavigationView {
	const errorMessage = asNonEmptyString(url.searchParams.get('error'));
	const successMessage = asNonEmptyString(url.searchParams.get('message'));
	const createdPageIdRaw = asNonEmptyString(url.searchParams.get('created'));
	const createdPageId = createdPageIdRaw ? Number(createdPageIdRaw) : null;
	const createdPageIdValid = Boolean(createdPageId && Number.isFinite(createdPageId) && createdPageId > 0);

	const navPages = [...pages].filter(isNavPage).sort(navSort);
	const availablePages = [...pages].filter((p) => !isNavPage(p)).sort(navSort);

	const nextNavOrder = (() => {
		const used = navPages
			.map((p) => (typeof p.navOrder === 'number' && Number.isFinite(p.navOrder) ? p.navOrder : null))
			.filter((n): n is number => typeof n === 'number');
		if (!used.length) return 1;
		return Math.max(...used) + 1;
	})();

	return {
		flash: {
			errorMessage,
			successMessage,
			createdPageId,
			createdPageIdValid,
		},
		summary: {
			pageCount: pages.length,
			navPageCount: navPages.length,
		},
		navPages,
		availablePages,
		nextNavOrder,
	};
}
