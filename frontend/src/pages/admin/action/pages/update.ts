import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { getAdminPage, updateAdminPage } from '../../../../features/pages/admin/api';
import { getAdminPageTemplate } from '../../../../features/pages/templates/admin/api';
import { getCmsPathReasonForTemplate, normalizeCmsPagePath } from '../../../../features/pages/core/pagePaths';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

function redirectWithMessage(path: string, message: string): string {
	const separator = path.includes('?') ? '&' : '?';
	return `${path}${separator}message=${encodeURIComponent(message)}`;
}

function redirectWithError(path: string, error: string): string {
	const separator = path.includes('?') ? '&' : '?';
	return `${path}${separator}error=${encodeURIComponent(error)}`;
}

function parseBool(form: FormData, name: string): boolean {
	return form.get(name) === 'true';
}

function parseOptionalNumber(value: FormDataEntryValue | null): number | null {
	const raw = String(value || '').trim();
	if (!raw) return null;
	const parsed = Number(raw);
	return Number.isFinite(parsed) ? parsed : null;
}

function readStructuredContent(
	form: FormData,
	structuredFields: Array<{ name: string; input: 'text' | 'textarea' | 'email' | 'select' }>,
): Record<string, unknown> {
	const content: Record<string, unknown> = {};
	structuredFields.forEach((field) => {
		const rawValue = form.get(`content.${field.name}`);
		content[field.name] = field.input === 'textarea'
			? String(rawValue || '')
			: String(rawValue || '').trim();
	});
	return content;
}

function mergeDirectContentFields(
	form: FormData,
	content: Record<string, unknown>,
	fields: string[],
): Record<string, unknown> {
	const next = { ...content };
	for (const field of fields) {
		const formKey = `content.${field}`;
		if (!form.has(formKey)) continue;
		next[field] = String(form.get(formKey) || '').trim();
	}
	return next;
}

function readErrorMessage(error: unknown): string {
	if (error && typeof error === 'object') {
		const detail = 'detail' in error ? error.detail : undefined;
		if (typeof detail === 'string' && detail.trim()) return detail.trim();
		if (detail && typeof detail === 'object' && 'detail' in detail && typeof detail.detail === 'string') {
			return detail.detail.trim();
		}
	}
	return 'The page could not be saved right now. Please try again.';
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const id = Number(String(form.get('id') || '').trim());

	if (!Number.isFinite(id) || id <= 0) {
		return redirect('/admin/pages?error=' + encodeURIComponent('Select a valid page before saving.'), 303);
	}

	const target = `/admin/pages/${encodeURIComponent(String(id))}`;
	const title = String(form.get('title') || '').trim();
	const rawPath = String(form.get('path') || '').trim();

	if (!title) return redirect(redirectWithError(target, 'Title is required.'), 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const headers = { cookie: request.headers.get('cookie') ?? '' };

	try {
		const currentPage = await getAdminPage(id, { apiBaseUrl, headers });
		const template = String(currentPage.template || '').trim().toLowerCase();

		if (!template) {
			return redirect(redirectWithError(target, 'This page is missing a template and cannot be saved.'), 303);
		}

		const path = template === 'home' ? '/' : normalizeCmsPagePath(rawPath);
		if (template !== 'home' && !rawPath) return redirect(redirectWithError(target, 'Path is required. Use a route like /about.'), 303);
		if (!path.startsWith('/')) return redirect(redirectWithError(target, 'Path must start with /. Example: /about'), 303);

		const reservedReason = getCmsPathReasonForTemplate(path, template);
		if (reservedReason) return redirect(redirectWithError(target, reservedReason), 303);

		const templateMeta = await getAdminPageTemplate(template, { apiBaseUrl, headers });

		const payload: Record<string, unknown> = {
			title,
			path,
			published: parseBool(form, 'published'),
			show_in_nav: template === 'home' ? false : parseBool(form, 'show_in_nav'),
			nav_label: template === 'home' ? null : String(form.get('nav_label') || '').trim() || null,
			nav_order: template === 'home' ? null : parseOptionalNumber(form.get('nav_order')),
			seo_title: String(form.get('seo_title') || '').trim() || null,
			seo_description: String(form.get('seo_description') || '').trim() || null,
		};

		if (template === 'content' || template === 'images' || template === 'home' || template === 'contact') {
			const rawJson = String(form.get('content_json') ?? '').trim();
			const candidate = rawJson ? rawJson : '{}';

			try {
				const parsedContent = JSON.parse(candidate);
				payload.content = template === 'home'
					? mergeDirectContentFields(
						form,
						parsedContent && typeof parsedContent === 'object' && !Array.isArray(parsedContent)
							? parsedContent as Record<string, unknown>
							: {},
						[
							'eyebrow',
							'heading',
							'intro',
							'text_alignment',
							'primary_label',
							'primary_url',
							'secondary_label',
							'secondary_url',
						],
					)
					: parsedContent;
			} catch {
				return redirect(redirectWithError(target, 'Page content must be valid JSON.'), 303);
			}
		} else if (templateMeta.structured_fields.length > 0) {
			payload.content = readStructuredContent(form, templateMeta.structured_fields);
		}

		await updateAdminPage(id, payload, { apiBaseUrl, headers });
		return redirect(redirectWithMessage(target, 'Page saved.'), 303);
	} catch (error) {
		return redirect(redirectWithError(target, readErrorMessage(error)), 303);
	}
};
