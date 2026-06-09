import type { SiteProfile, SiteLocalization } from '../../../../siteProfile/core/types';
import type {
	OrionDefaultPageDefinition,
	OrionSiteProfileProposal,
	OrionSummary,
} from './types';

export type SiteProfileDisplay = {
	profile: SiteProfile;
	starterPages: OrionDefaultPageDefinition[];
};

function defaultLocalization(): SiteLocalization {
	return {
		admin_locale: 'en',
		fallback_locale: 'en',
		enabled_locales: ['en'],
	};
}

const DEFAULT_SITE_PROFILE_TEMPLATES = ['home', 'content', 'images', 'contact'] as const;
const DEFAULT_SITE_PROFILE_PAGE_TITLES = ['Home', 'About', 'Contact'] as const;

function tokenizeValue(value: string): string {
	const compact = value
		.trim()
		.toLowerCase()
		.replace(/[-_/]+/g, ' ')
		.replace(/\s+/g, ' ');
	if (!compact) return '';
	return compact.split(' ').filter(Boolean).join('_');
}

function baseSiteProfile(saved?: SiteProfile | null): SiteProfile {
	return saved ?? {
		id: 1,
		profile_key: 'general_website',
		profile_version: '1',
		label: 'General Website',
		description: 'General website setup.',
		status: 'active',
		is_active: true,
		media_vocabulary: {
			roles: [],
			collections: [],
		},
		localization: defaultLocalization(),
		enabled_templates: [],
		default_pages: [],
		template_defaults: {},
		setup_questions: [],
		agent_notes: '',
		metadata: {},
		created_at: null,
		updated_at: null,
	};
}

function pagePathForTitle(title: string): string {
	const normalized = title.trim().toLowerCase();
	if (normalized === 'home') return '/';
	return `/${normalized.replace(/\s+/g, '-')}`;
}

function pageTemplateForTitle(title: string): string {
	const normalized = title.trim().toLowerCase();
	if (normalized === 'home') return 'home';
	if (normalized === 'gallery') return 'images';
	if (normalized === 'contact') return 'contact';
	return 'content';
}

function cleanSiteTypePhrase(value: string): string {
	return value.trim().replace(/\s+(site|website)$/i, '').trim();
}

function descriptionFromSummary(summary: OrionSummary): string {
	const primaryWork = summary.primary_work.trim().toLowerCase();
	const businessType = summary.business_type.trim();
	const audience = summary.audience.trim().toLowerCase();

	if (primaryWork && businessType && audience) {
		return `Website for a ${businessType} focused on ${primaryWork}, serving ${audience}.`;
	}
	if (primaryWork && businessType) {
		return `Website for a ${businessType} focused on ${primaryWork}.`;
	}
	if (primaryWork) {
		return `Website focused on ${primaryWork}.`;
	}
	if (businessType) {
		return `Website for a ${businessType}.`;
	}
	return '';
}

function labelFromProfileKey(profileKey: string): string {
	const compact = profileKey.trim().replace(/[_-]+/g, ' ');
	if (!compact) return 'General Website';

	const words = compact
		.split(/\s+/)
		.filter(Boolean)
		.map((part) => {
			const lowered = part.toLowerCase();
			if (lowered === 'artist') return 'General';
			if (lowered === 'portfolio') return 'Website';
			return part.charAt(0).toUpperCase() + part.slice(1).toLowerCase();
		});

	return words.join(' ') || 'General Website';
}

function baseAlreadyImpliesSiteType(base: string, siteType: string): boolean {
	if (!base || !siteType) return false;
	return base === siteType || base.endsWith(`_${siteType}`);
}

function derivedProfileKey(summary: OrionSummary, saved?: SiteProfile | null): string {
	const explicit = tokenizeValue(summary.suggested_profile_key);
	if (explicit) return explicit;

	const siteType = tokenizeValue(summary.site_type);
	const businessType = tokenizeValue(summary.business_type);
	const primaryWork = tokenizeValue(summary.primary_work);
	const base = businessType || primaryWork;

	if (siteType === 'services') return base ? `${base}_site` : 'services_site';
	if (siteType === 'portfolio') return base ? `${base}_portfolio` : 'portfolio_site';
	if (siteType) {
		if (baseAlreadyImpliesSiteType(base, siteType)) return base;
		return base && base !== siteType ? `${base}_${siteType}` : `${siteType}_site`;
	}
	if (base) return `${base}_site`;

	return saved?.profile_key || 'general_website';
}

function currentSummaryCardKey(summary: OrionSummary): string | null {
	return typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
}

function starterPagesFromSummary(summary: OrionSummary, saved?: SiteProfile | null): OrionDefaultPageDefinition[] {
	const cardKey = currentSummaryCardKey(summary);
	const titles = cardKey === 'starter_pages'
		? (summary.suggested_default_pages.length ? summary.suggested_default_pages : [...DEFAULT_SITE_PROFILE_PAGE_TITLES])
		: saved?.default_pages.map((page) => page.title) ?? [];

	return titles.map((title) => ({
		title,
		path: pagePathForTitle(title),
		template: pageTemplateForTitle(title),
	}));
}

export function siteProfileDisplayFromProposal(
	proposal: OrionSiteProfileProposal,
	saved?: SiteProfile | null,
): SiteProfileDisplay {
	const base = baseSiteProfile(saved);
	const starterPages = proposal.default_pages.length ? proposal.default_pages : base.default_pages;

	return {
		profile: {
			...base,
			profile_key: proposal.profile_key || base.profile_key,
			profile_version: proposal.profile_version || base.profile_version,
			label: proposal.label || base.label,
			description: proposal.description || base.description,
			status: proposal.status || base.status,
			is_active: proposal.is_active,
			enabled_templates: proposal.enabled_templates,
			default_pages: starterPages,
			agent_notes: proposal.agent_notes,
			metadata: proposal.metadata,
		},
		starterPages,
	};
}

export function siteProfileDisplayFromSummary(
	summary: OrionSummary,
	saved: SiteProfile,
): SiteProfileDisplay {
	const base = baseSiteProfile(saved);
	const cardKey = currentSummaryCardKey(summary);
	const profileKey = derivedProfileKey(summary, saved);
	const starterPages = starterPagesFromSummary(summary, saved);
	const siteTypePhrase = cleanSiteTypePhrase(summary.site_type);
	const enabledTemplates = cardKey === 'starter_pages'
		? (summary.suggested_templates.length ? summary.suggested_templates : [...DEFAULT_SITE_PROFILE_TEMPLATES])
		: base.enabled_templates;

	return {
		profile: {
			...base,
			profile_key: profileKey,
			label: labelFromProfileKey(profileKey),
			description: descriptionFromSummary(summary) || base.description,
			media_vocabulary: base.media_vocabulary,
			enabled_templates: enabledTemplates,
			default_pages: cardKey === 'starter_pages' ? starterPages : (starterPages.length ? starterPages : base.default_pages),
			agent_notes: [
				siteTypePhrase ? `Site type: ${siteTypePhrase}` : '',
				summary.business_type ? `Business type: ${summary.business_type}` : '',
				summary.primary_work ? `Primary work: ${summary.primary_work}` : '',
				summary.audience ? `Audience: ${summary.audience}` : '',
			].filter(Boolean).join('; ') || base.agent_notes,
		},
		starterPages,
	};
}
