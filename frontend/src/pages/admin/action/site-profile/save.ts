import type { APIRoute } from 'astro';

import {
	getStarterCategoryDefinition,
	starterPagesForCategory,
	starterTemplatesForPages,
} from '../../../../features/orion/core/workflow/siteProfile';
import { getAdminSiteProfile, updateAdminSiteProfile } from '../../../../features/siteProfile/admin/api';
import type { SiteProfile } from '../../../../features/siteProfile/core/types';
import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

function csvList(value: FormDataEntryValue | null): string[] {
	const seen = new Set<string>();
	return String(value || '')
		.split(',')
		.map((item) => item.trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, ''))
		.filter(Boolean)
		.filter((item) => {
			if (seen.has(item)) return false;
			seen.add(item);
			return true;
	});
}

function readDraftProposal(value: FormDataEntryValue | null): Partial<SiteProfile> | null {
	const raw = String(value || '').trim();
	if (!raw) return null;

	try {
		const parsed = JSON.parse(raw);
		if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return null;
		return parsed as Partial<SiteProfile>;
	} catch {
		return null;
	}
}

function isDefaultPageDefinition(value: unknown): value is SiteProfile['default_pages'][number] {
	return Boolean(
		value
		&& typeof value === 'object'
		&& !Array.isArray(value)
		&& typeof (value as { title?: unknown }).title === 'string'
		&& typeof (value as { path?: unknown }).path === 'string'
		&& typeof (value as { template?: unknown }).template === 'string',
	);
}

function metadataStringValue(metadata: unknown, key: string): string {
	if (!metadata || typeof metadata !== 'object' || Array.isArray(metadata)) return '';
	const value = (metadata as Record<string, unknown>)[key];
	return typeof value === 'string' ? value : '';
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const profileKey = String(form.get('profile_key') || '').trim();
	const starterCategoryKeyValue = String(form.get('starter_category_key') || '').trim();
	const starterCategoryKey = getStarterCategoryDefinition(starterCategoryKeyValue)?.key || '';
	const adminLocale = String(form.get('admin_locale') || '').trim().toLowerCase();
	const draftProposal = readDraftProposal(form.get('orion_draft_proposal'));
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const headers = { cookie: request.headers.get('cookie') ?? '' };

	try {
		const current = await getAdminSiteProfile({ apiBaseUrl, headers });
		const enabledLocales = current.localization.enabled_locales.length
			? current.localization.enabled_locales
			: ['en'];
		const nextAdminLocale = enabledLocales.includes(adminLocale)
			? adminLocale
			: current.localization.admin_locale;
		const draftedProfileKey = String(draftProposal?.profile_key || current.profile_key || '').trim() || current.profile_key;
		const nextProfileKey = profileKey || draftedProfileKey;
		const draftedLabel = String(draftProposal?.label || current.label || '').trim() || current.label;
		const nextCollections = csvList(form.get('collections'));
		const nextMetadata = {
			...(current.metadata && typeof current.metadata === 'object' ? current.metadata : {}),
			...(draftProposal?.metadata && typeof draftProposal.metadata === 'object' ? draftProposal.metadata : {}),
		};
		const categoryDefaultPages = starterCategoryKey ? starterPagesForCategory(starterCategoryKey) : [];
		const categoryTemplates = categoryDefaultPages.length ? starterTemplatesForPages(categoryDefaultPages) : [];
		const draftStarterCategoryKey = metadataStringValue(draftProposal?.metadata, 'starter_category_key');
		if (starterCategoryKey) {
			nextMetadata.starter_category_key = starterCategoryKey;
		} else {
			delete nextMetadata.starter_category_key;
		}

		const next = {
			...current,
			profile_key: nextProfileKey,
			profile_version: String(draftProposal?.profile_version || current.profile_version || '').trim() || current.profile_version,
			label: nextProfileKey === 'general_website' || nextProfileKey === 'artist_portfolio'
				? 'General Website'
				: draftedLabel,
			description: String(draftProposal?.description || current.description || '').trim() || current.description,
			status: String(draftProposal?.status || current.status || '').trim() || current.status,
			is_active: typeof draftProposal?.is_active === 'boolean' ? draftProposal.is_active : current.is_active,
			localization: {
				...current.localization,
				admin_locale: nextAdminLocale,
			},
			media_vocabulary: {
				...current.media_vocabulary,
				collections: nextCollections,
			},
			enabled_templates: starterCategoryKey && starterCategoryKey !== draftStarterCategoryKey && categoryTemplates.length
				? categoryTemplates
				: Array.isArray(draftProposal?.enabled_templates)
					? draftProposal.enabled_templates.filter((item): item is string => typeof item === 'string')
					: categoryTemplates.length
						? categoryTemplates
						: current.enabled_templates,
			default_pages: starterCategoryKey && starterCategoryKey !== draftStarterCategoryKey && categoryDefaultPages.length
				? categoryDefaultPages
				: Array.isArray(draftProposal?.default_pages)
					? draftProposal.default_pages.filter(isDefaultPageDefinition)
					: categoryDefaultPages.length
						? categoryDefaultPages
						: current.default_pages,
			agent_notes: typeof draftProposal?.agent_notes === 'string' ? draftProposal.agent_notes : current.agent_notes,
			metadata: nextMetadata,
		};

		await updateAdminSiteProfile(next, { apiBaseUrl, headers });
		return redirect(`${redirectWithMessageKey('/admin/site-profile', 'admin.actions.site_profile.saved')}&orion_site_profile_saved=1`, 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: '';
		return redirect(
			message
				? redirectWithErrorText('/admin/site-profile', message)
				: redirectWithErrorKey('/admin/site-profile', 'admin.actions.site_profile.save_failed'),
			303,
		);
	}
};
