import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { normalizeCmsPagePath } from '../../../../features/pages/core/pagePaths';
import { createAdminPage } from '../../../../features/pages/admin/api';
import { getAdminPageTemplate } from '../../../../features/pages/templates/admin/api';
import { createDefaultContactSectionsContent } from '../../../../features/pages/templates/contact/sections/defaults';
import { createDefaultContentSectionsContent } from '../../../../features/pages/templates/content/sections/defaults';
import { createDefaultHomeSectionsContent } from '../../../../features/pages/templates/home/sections/defaults';

type TemplateField = {
	name: string;
	input: 'text' | 'textarea' | 'email' | 'select';
	default?: string;
	options?: Array<{ value: string; label: string }>;
};

type TemplateMetadata = {
	value: string;
	label: string;
	description: string;
	structured_fields: TemplateField[];
};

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

function seedInitialContentFromTemplate(templateMeta: TemplateMetadata): Record<string, unknown> | null {
	if (!templateMeta.structured_fields?.length) return {};
	const content: Record<string, unknown> = {};

	for (const field of templateMeta.structured_fields) {
		const fieldName = String(field.name || '').trim();
		if (!fieldName) continue;

		const explicitDefault = typeof field.default === 'string' ? field.default : undefined;
		if (typeof explicitDefault === 'string') {
			content[fieldName] = explicitDefault;
			continue;
		}

		if (
			fieldName === 'layout_variant' &&
			Array.isArray(field.options) &&
			field.options.some((option) => option.value === 'centered')
		) {
			content[fieldName] = 'centered';
			continue;
		}

		content[fieldName] = '';
	}

	return content;
}

async function loadTemplateMetadata(
	apiBaseUrl: string,
	cookie: string,
	template: string,
): Promise<TemplateMetadata> {
	return await getAdminPageTemplate(template, {
		apiBaseUrl,
		headers: { cookie },
	}) as TemplateMetadata;
}

function readErrorMessage(error: unknown): string {
	if (error && typeof error === 'object') {
		const detail = 'detail' in error ? (error as any).detail : undefined;
		if (detail && typeof detail === 'object' && 'detail' in detail) {
			const nested = (detail as any).detail;
			if (Array.isArray(nested) && nested.length > 0) {
				const first = nested[0];
				const location = Array.isArray(first?.loc) ? first.loc.join('.') : '';
				const message = typeof first?.msg === 'string' ? first.msg : '';
				if (message) return location ? `${location}: ${message}` : message;
			}
			if (typeof nested === 'string' && nested.trim()) return nested.trim();
		}
	}

	return error instanceof Error && error.message.trim()
		? error.message.trim()
		: '';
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
	let content: Record<string, unknown> | null = null;
	if (template === 'home') {
		content = createDefaultHomeSectionsContent();
	} else if (template === 'content') {
		content = createDefaultContentSectionsContent();
	} else if (template === 'contact') {
		content = createDefaultContactSectionsContent();
	} else {
		try {
			const templateMeta = await loadTemplateMetadata(apiBaseUrl, cookie, template);
			content = seedInitialContentFromTemplate(templateMeta);
		} catch {
			content = null;
		}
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
		const message = readErrorMessage(error);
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
