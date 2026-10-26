import type { APIRoute } from 'astro';

import {
	getSiteProfileTypeDefinition,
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

function metadataStringValue(metadata: unknown, key: string): string {
	if (!metadata || typeof metadata !== 'object' || Array.isArray(metadata)) return '';
	const value = (metadata as Record<string, unknown>)[key];
	return typeof value === 'string' ? value : '';
}

function siteProfileTypeMetadataValue(metadata: unknown): string {
	return metadataStringValue(metadata, 'site_profile_type_key') || metadataStringValue(metadata, 'starter_category_key');
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const siteProfileTypeKeyValue = String(form.get('site_profile_type_key') || '').trim();
	const siteProfileTypeKey = getSiteProfileTypeDefinition(siteProfileTypeKeyValue)?.key || '';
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
		const nextProfileKey = draftedProfileKey;
		const draftedLabel = String(draftProposal?.label || current.label || '').trim() || current.label;
		const nextCollections = csvList(form.get('collections'));
		const nextMetadata = {
			...(current.metadata && typeof current.metadata === 'object' ? current.metadata : {}),
			...(draftProposal?.metadata && typeof draftProposal.metadata === 'object' ? draftProposal.metadata : {}),
		};
		if (siteProfileTypeKey) {
			nextMetadata.site_profile_type_key = siteProfileTypeKey;
		} else {
			delete nextMetadata.site_profile_type_key;
		}
		delete nextMetadata.starter_category_key;
		const draftSiteProfileTypeKey = siteProfileTypeMetadataValue(draftProposal?.metadata);
		if (siteProfileTypeKey && siteProfileTypeKey !== draftSiteProfileTypeKey) {
			delete nextMetadata.starter_page_paths;
		}

		// The update body takes every field except the read-only ones.
		const { id: _id, created_at: _createdAt, updated_at: _updatedAt, ...editable } = current;
		const next = {
			...editable,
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
			agent_notes: typeof draftProposal?.agent_notes === 'string' ? draftProposal.agent_notes : current.agent_notes,
			metadata: nextMetadata,
		};

		await updateAdminSiteProfile(next, { apiBaseUrl, headers });
		return redirect(`${redirectWithMessageKey('/admin/site-profile', 'admin.site_profile.starter_setup.actions.saved')}&orion_site_profile_saved=1`, 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: '';
		return redirect(
			message
				? redirectWithErrorText('/admin/site-profile', message)
				: redirectWithErrorKey('/admin/site-profile', 'admin.site_profile.starter_setup.actions.save_failed'),
			303,
		);
	}
};
