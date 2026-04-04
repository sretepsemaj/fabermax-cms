import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { normalizeCmsPagePath } from '../../../../features/pages/core/pagePaths';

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

function joinUrl(base: string, path: string): string {
	const b = base.endsWith('/') ? base : `${base}/`;
	const p = path.startsWith('/') ? path.slice(1) : path;
	return `${b}${p}`;
}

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
		case 'about':
			return 'About';
		case 'contact':
			return 'Contact';
		case 'story':
			return 'Story';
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
	const fromTitle = slugify(title);
	if (fromTitle) return `/${fromTitle}`;

	switch (template) {
		case 'about':
			return '/about';
		case 'contact':
			return '/contact';
		case 'story':
			return '/story';
		case 'photos':
			return '/photos-page';
		default:
			return `/page-${Date.now()}`;
	}
}

function seedInitialContentFromTemplate(templateMeta: TemplateMetadata): Record<string, unknown> | null {
	if (!templateMeta.structured_fields?.length) return null;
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
	const url = joinUrl(apiBaseUrl, `/admin/page-templates/${encodeURIComponent(template)}`);
	const response = await fetch(url, {
		headers: {
			cookie,
		},
		credentials: 'include',
	});
	if (!response.ok) {
		throw new Error('Could not load template metadata.');
	}
	return (await response.json()) as TemplateMetadata;
}

function redirectWithError(error: string): string {
	return `/admin/pages?error=${encodeURIComponent(error)}&create=1`;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	const formData = await request.formData();

	const template = String(formData.get('template') || '')
		.trim()
		.toLowerCase();

	if (!template) {
		return redirect(redirectWithError('Please select a template.'), 303);
	}

	const rawTitle = String(formData.get('title') || '').trim();
	const rawPath = String(formData.get('path') || '').trim();

	const title = rawTitle || defaultTitle(template);
	const path = normalizeCmsPagePath(rawPath || defaultPath(template, title));
	let content: Record<string, unknown> | null = null;
	if (template === 'content') {
		content = {};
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
		path,
		template,
		published: false,
		show_in_nav: false,
		nav_label: null,
		nav_order: null,
		seo_title: null,
		seo_description: null,
		content,
	};

	const saveUrl = joinUrl(apiBaseUrl, '/admin/pages');
	const created = await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie,
		},
		body: JSON.stringify(payload),
		credentials: 'include',
	});

	if (!created.ok) {
		let detail = 'Could not create a new page right now. Please try again.';
		try {
			const data = await created.json();
			if (typeof data?.detail === 'string' && data.detail.trim()) {
				detail = data.detail.trim();
			}
		} catch {
			// keep fallback message
		}
		return redirect(redirectWithError(detail), 303);
	}

	const page = await created.json();
	const id = Number(page?.id);

	if (!Number.isFinite(id) || id <= 0) {
		return redirect(redirectWithError('Page was created but no valid page id was returned.'), 303);
	}

	return redirect(
		`/admin/pages/${encodeURIComponent(String(id))}?message=${encodeURIComponent('Page created. Continue editing below.')}`,
		303,
	);
};