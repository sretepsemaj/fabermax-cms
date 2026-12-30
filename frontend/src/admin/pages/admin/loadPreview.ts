import type { AstroGlobal } from 'astro';
import { pictureFirstResponse } from '../public/pictureFirst';
import { previewAdminPage } from './api';
import { loadAdminPage, requireAdminOrRedirect } from './ssr';
import { getSiteConfig } from '../../site-settings/public/api';
import { forwardCookieHeaders, getSsrApiBaseUrl } from '../../../lib/ssr';
import type { CmsPage } from '../core/types';

export async function loadPreview(Astro: AstroGlobal) {
	// @clause DES-ADM-2 — GET reads one saved page; POST previews validated unsaved edits.
	// Both are authenticated and draw with the visitor's layout without saving.

	function privatePreview(headers: Headers) {
		headers.set('X-Robots-Tag', 'noindex');
		headers.set('Cache-Control', 'private, no-store');
	}
	privatePreview(Astro.response.headers);
	const redirect = await requireAdminOrRedirect(Astro).catch(() => new Response('Preview unavailable', { status: 503 }));
	if (redirect || !['POST', 'GET'].includes(Astro.request.method)) {
		const response = redirect ?? Astro.redirect('/admin/pages');
		privatePreview(response.headers);
		return response;
	}
	const apiBaseUrl = getSsrApiBaseUrl(Astro);
	let page: CmsPage | null = null;
	let problem = '';
	if (Astro.request.method === 'GET') {
		const rawId = Astro.url.searchParams.get('id') ?? '';
		const id = Number(rawId);
		if (/^[1-9]\d*$/.test(rawId) && Number.isSafeInteger(id)) {
			const saved = await loadAdminPage(Astro, id).catch(() => null);
			if (saved?.id === id) page = saved;
		}
		if (!page) Astro.response.status = 404;
	} else {
		try {
			const form = await Astro.request.formData();
			const id = Number(String(form.get('id') || ''));
			const content = JSON.parse(String(form.get('content_json') || '{}'));
			page = await previewAdminPage(id, content, { apiBaseUrl, headers: forwardCookieHeaders(Astro) });
		} catch (error) {
			Astro.response.status = 400;
			problem = error instanceof Error ? error.message : String(error);
		}
	}
	let documentHtml: string | undefined;
	if (page) {
		const site = await getSiteConfig({ apiBaseUrl }).catch(() => null);
		const response = await pictureFirstResponse(Astro, site, page.path, page);
		Astro.response.status = response.status;
		documentHtml = await response.text();
	}
	return { documentHtml, problem };
}
