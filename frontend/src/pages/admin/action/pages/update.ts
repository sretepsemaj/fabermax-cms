import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { getAdminPage, updateAdminPage } from '../../../../features/pages/admin/api';
import { getAdminPageTemplate } from '../../../../features/pages/templates/admin/api';
import { getCmsPathReasonForTemplate, normalizeCmsPagePath } from '../../../../features/pages/core/pagePaths';
import { isPageSectionsContent, normalizePageSectionsContent } from '../../../../features/pages/sections/core/normalize';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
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

function readErrorMessage(error: unknown): string {
	if (error && typeof error === 'object') {
		const detail = 'detail' in error ? error.detail : undefined;
		if (typeof detail === 'string' && detail.trim()) return detail.trim();
		if (detail && typeof detail === 'object' && 'detail' in detail && typeof detail.detail === 'string') {
			return detail.detail.trim();
		}
	}
	return '';
}

function reservedPathErrorKey(reason: string): string | null {
	if (reason === 'The root path / is reserved for the Home template.') return 'admin.actions.pages.update.root_reserved';
	if (reason === 'The /media route is intentionally owned by media files.') return 'admin.actions.pages.update.media_reserved';
	if (reason === 'The /photos route is intentionally owned by the photos landing page.') return 'admin.actions.pages.update.photos_reserved';
	if (reason === 'Admin and API namespaces are reserved for application routes.') return 'admin.actions.pages.update.app_namespace_reserved';
	return null;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const id = Number(String(form.get('id') || '').trim());

	if (!Number.isFinite(id) || id <= 0) {
		return redirect(redirectWithErrorKey('/admin/pages', 'admin.actions.pages.update.invalid_page'), 303);
	}

	const target = `/admin/pages/${encodeURIComponent(String(id))}`;
	const title = String(form.get('title') || '').trim();
	const rawPath = String(form.get('path') || '').trim();

	if (!title) return redirect(redirectWithErrorKey(target, 'admin.actions.pages.update.title_required'), 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const headers = { cookie: request.headers.get('cookie') ?? '' };

	try {
		const currentPage = await getAdminPage(id, { apiBaseUrl, headers });
		const template = String(currentPage.template || '').trim().toLowerCase();

		if (!template) {
			return redirect(redirectWithErrorKey(target, 'admin.actions.pages.update.missing_template'), 303);
		}

		const path = template === 'home' ? '/' : normalizeCmsPagePath(rawPath);
		if (template !== 'home' && !rawPath) return redirect(redirectWithErrorKey(target, 'admin.actions.pages.update.path_required'), 303);
		if (!path.startsWith('/')) return redirect(redirectWithErrorKey(target, 'admin.actions.pages.update.path_start'), 303);

		const reservedReason = getCmsPathReasonForTemplate(path, template);
		if (reservedReason) {
			const key = reservedPathErrorKey(reservedReason);
			return redirect(key ? redirectWithErrorKey(target, key) : redirectWithErrorText(target, reservedReason), 303);
		}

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

		if (template === 'content' || template === 'media' || template === 'home' || template === 'contact') {
			const rawJson = String(form.get('content_json') ?? '').trim();
			const candidate = rawJson ? rawJson : '{}';

			try {
				const parsedContent = JSON.parse(candidate);
				payload.content = isPageSectionsContent(parsedContent)
					? normalizePageSectionsContent(parsedContent)
					: parsedContent;
			} catch {
				return redirect(redirectWithErrorKey(target, 'admin.actions.pages.update.content_json'), 303);
			}
		} else if (templateMeta.structured_fields.length > 0) {
			payload.content = readStructuredContent(form, templateMeta.structured_fields);
		}

		await updateAdminPage(id, payload, { apiBaseUrl, headers });
		return redirect(redirectWithMessageKey(target, 'admin.actions.pages.update.saved'), 303);
	} catch (error) {
		const message = readErrorMessage(error);
		return redirect(
			message
				? redirectWithErrorText(target, message)
				: redirectWithErrorKey(target, 'admin.actions.pages.update.save_failed'),
			303,
		);
	}
};
