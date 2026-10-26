import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { normalizeCmsPagePath } from '../../../../features/pages/core/pagePaths';
import { createAdminPage } from '../../../../features/pages/admin/api';
import { createDefaultContactSectionsContent } from '../../../../features/pages/templates/contact/sections/defaults';
import { createDefaultContentSectionsContent } from '../../../../features/pages/templates/content/sections/defaults';
import { createDefaultHomeSectionsContent } from '../../../../features/pages/templates/home/sections/defaults';
import { pageErrorKey, pageErrorMessage } from '../../../../features/pages/admin/errors';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

function defaultTitle(template: string): string {
	switch (template) {
		case 'home':
			return 'Home';
		case 'about':
			return 'About';
		case 'contact':
			return 'Contact';
		case 'story':
			return 'Story';
		case 'media':
			return 'Media';
		case 'photos':
			return 'Photos';
		default:
			return 'Untitled Page';
	}
}

function slugify(value: string): string {
	return String(value || '')
		.trim()
		.toLowerCase()
		.replace(/[^a-z0-9]+/g, '-')
		.replace(/^-+|-+$/g, '');
}

function defaultPath(template: string, title: string): string {
	if (template === 'home') return '/';

	const fromTitle = slugify(title);
	if (fromTitle) return `/${fromTitle}`;

	switch (template) {
		case 'about':
			return '/about';
		case 'contact':
			return '/contact';
		case 'story':
			return '/story';
		case 'media':
			return '/media';
		case 'photos':
			return '/photos-page';
		default:
			return `/page-${Date.now()}`;
	}
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	const formData = await request.formData();

	const template = String(formData.get('template') || '')
		.trim()
		.toLowerCase();

	if (!template) {
		return redirect(redirectWithErrorKey('/admin/pages?create=1', 'admin.actions.pages.create.select_template'), 303);
	}

	const rawTitle = String(formData.get('title') || '').trim();
	const rawPath = String(formData.get('path') || '').trim();

	const title = rawTitle || defaultTitle(template);
	const path = normalizeCmsPagePath(rawPath || defaultPath(template, title));
	// Empty content asks the backend for the template's default content.
	let content: Record<string, unknown> = {};
	if (template === 'home') {
		content = createDefaultHomeSectionsContent();
	} else if (template === 'content') {
		content = createDefaultContentSectionsContent();
	} else if (template === 'contact') {
		content = createDefaultContactSectionsContent();
	}

	const payload = {
		title,
		path: template === 'home' ? '/' : path,
		template,
		published: false,
		show_in_nav: false,
		nav_label: null,
		nav_order: null,
		seo_title: null,
		seo_description: null,
		content,
	};

	let page;
	try {
		page = await createAdminPage(payload as any, {
			apiBaseUrl,
			headers: { cookie },
		});
	} catch (error) {
		const key = pageErrorKey(error);
		if (key) return redirect(redirectWithErrorKey('/admin/pages?create=1', key), 303);
		const message = pageErrorMessage(error);
		return redirect(
			message
				? redirectWithErrorText('/admin/pages?create=1', message)
				: redirectWithErrorKey('/admin/pages?create=1', 'admin.actions.pages.create.failed'),
			303,
		);
	}

	const id = Number(page?.id);

	if (!Number.isFinite(id) || id <= 0) {
		return redirect(redirectWithErrorKey('/admin/pages?create=1', 'admin.actions.pages.create.missing_id'), 303);
	}

	return redirect(
		redirectWithMessageKey(`/admin/pages/${encodeURIComponent(String(id))}`, 'admin.actions.pages.create.created'),
		303,
	);
};
