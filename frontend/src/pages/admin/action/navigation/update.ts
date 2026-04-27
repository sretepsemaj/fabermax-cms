import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { updateAdminPage } from '../../../../features/pages/core/api';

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

function parseOptionalNumber(value: FormDataEntryValue | null): number | null {
	const raw = String(value || '').trim();
	if (!raw) return null;

	const parsed = Number(raw);
	return Number.isFinite(parsed) ? parsed : null;
}

function readErrorMessage(error: unknown): string {
	if (error && typeof error === 'object') {
		const detail = 'detail' in error ? (error as any).detail : undefined;

		if (typeof detail === 'string' && detail.trim()) return detail.trim();

		if (detail && typeof detail === 'object' && 'detail' in detail) {
			const nestedDetail = (detail as any).detail;
			if (typeof nestedDetail === 'string' && nestedDetail.trim()) {
				return nestedDetail.trim();
			}
		}
	}

	return 'Navigation item could not be saved right now. Please try again.';
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const target = '/admin/navigation';
	const form = await request.formData();
	const intent = String(form.get('intent') || 'save').trim();
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const headers = { cookie: request.headers.get('cookie') ?? '' };

	try {
		if (intent === 'attach') {
			const pageId = Number(String(form.get('page_id') || '').trim());

			if (!Number.isFinite(pageId) || pageId <= 0) {
				return redirect(redirectWithError(target, 'Select a valid page to add to navigation.'), 303);
			}

			const next_nav_order = parseOptionalNumber(form.get('next_nav_order'));

			await updateAdminPage(
				pageId,
				{
					show_in_nav: true,
					nav_label: String(form.get('nav_label') || '').trim() || null,
					nav_order: next_nav_order,
				},
				{ apiBaseUrl, headers },
			);

			return redirect(redirectWithMessage(target, 'Page added to navigation.'), 303);
		}

		const id = Number(String(form.get('id') || '').trim());

		if (!Number.isFinite(id) || id <= 0) {
			return redirect(redirectWithError(target, 'Select a valid page before saving.'), 303);
		}

		if (intent === 'remove') {
			const clear_nav_order = String(form.get('clear_nav_order') || 'true') === 'true';

			await updateAdminPage(
				id,
				{
					show_in_nav: false,
					nav_order: clear_nav_order ? null : undefined,
				},
				{ apiBaseUrl, headers },
			);

			return redirect(redirectWithMessage(target, 'Removed from navigation.'), 303);
		}

		await updateAdminPage(
			id,
			{
				show_in_nav: true,
				nav_label: String(form.get('nav_label') || '').trim() || null,
				nav_order: parseOptionalNumber(form.get('nav_order')),
			},
			{ apiBaseUrl, headers },
		);

		return redirect(redirectWithMessage(target, 'Navigation item saved.'), 303);
	} catch (error) {
		return redirect(redirectWithError(target, readErrorMessage(error)), 303);
	}
};