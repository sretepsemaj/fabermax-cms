import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';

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

function readTrimmed(form: FormData, name: string): string {
	return String(form.get(name) || '').trim();
}

function readOptionalString(form: FormData, name: string): string | null {
	const value = readTrimmed(form, name);
	return value ? value : null;
}

function assertOneOf<T extends string>(value: string, allowed: readonly T[], label: string): T {
	if ((allowed as readonly string[]).includes(value)) return value as T;
	throw new Error(`${label} must be one of: ${allowed.join(', ')}`);
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const target = '/admin/navigation';
	const form = await request.formData();

	try {
		const layoutPreset = assertOneOf(readTrimmed(form, 'layoutPreset'), [
			'logo-left-links-right',
			'logo-left-cta-right',
			'logo-centered-links',
		] as const, 'Layout preset');

		const navFontSize = assertOneOf(readTrimmed(form, 'navFontSize'), ['sm', 'md', 'lg'] as const, 'Nav font size');
		const navFontWeight = assertOneOf(
			readTrimmed(form, 'navFontWeight'),
			['normal', 'medium', 'semibold'] as const,
			'Nav font weight'
		);
		const headerHeight = assertOneOf(
			readTrimmed(form, 'headerHeight'),
			['compact', 'standard', 'tall'] as const,
			'Header height'
		);
		const linkSpacing = assertOneOf(
			readTrimmed(form, 'linkSpacing'),
			['tight', 'normal', 'wide'] as const,
			'Link spacing'
		);

		const sticky = parseBool(form, 'sticky');
		const useSiteNameFallback = parseBool(form, 'useSiteNameFallback');

		const ctaEnabled = parseBool(form, 'ctaEnabled');
		const ctaLabel = readOptionalString(form, 'ctaLabel');
		const ctaHref = readOptionalString(form, 'ctaHref');

		if (ctaEnabled && (!ctaLabel || !ctaHref)) {
			return redirect(redirectWithError(target, 'CTA label and href are required when CTA is enabled.'), 303);
		}

		const payload = {
			layout_preset: layoutPreset,
			sticky,
			background_color: readOptionalString(form, 'backgroundColor'),
			text_color: readOptionalString(form, 'textColor'),
			border_color: readOptionalString(form, 'borderColor'),
			use_site_name_fallback: useSiteNameFallback,
			nav_font_family: readOptionalString(form, 'navFontFamily'),
			nav_font_size: navFontSize,
			nav_font_weight: navFontWeight,
			header_height: headerHeight,
			link_spacing: linkSpacing,
			cta_enabled: ctaEnabled,
			cta_label: ctaLabel,
			cta_href: ctaHref,
			cta_background_color: readOptionalString(form, 'ctaBackgroundColor'),
			cta_text_color: readOptionalString(form, 'ctaTextColor'),
		};

		const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
		const upstreamUrl = joinUrl(apiBaseUrl, '/admin/header-nav');

		const response = await fetch(upstreamUrl, {
			method: 'PUT',
			headers: {
				'Content-Type': 'application/json',
				cookie: request.headers.get('cookie') ?? '',
			},
			body: JSON.stringify(payload),
			credentials: 'include',
		});

		if (!response.ok) {
			return redirect(redirectWithError(target, 'Nav theme could not be saved right now. Please try again.'), 303);
		}

		return redirect(redirectWithMessage(target, 'Nav theme saved.'), 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: 'Nav theme could not be saved right now. Please try again.';
		return redirect(redirectWithError(target, message), 303);
	}
};
