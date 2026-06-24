import type { OrionDefaultPageDefinition } from './types';

export const SITE_PROFILE_STARTER_CATEGORY_DEFINITIONS = [
	{
		key: 'home_service',
		label: 'Home Service',
		starterPages: ['Home', 'Services', 'About', 'Service Area', 'Contact'],
		keywords: ['plumber', 'plumbing', 'hvac', 'heating', 'cooling', 'electrician', 'electrical', 'landscaper', 'landscaping', 'cleaner', 'cleaning', 'contractor', 'roofing', 'roofer', 'handyman', 'painter', 'remodeling', 'renovation'],
	},
	{
		key: 'food_service',
		label: 'Food Service',
		starterPages: ['Home', 'Menu', 'About', 'Gallery', 'Contact'],
		keywords: ['restaurant', 'cafe', 'coffee shop', 'bakery', 'catering', 'food truck', 'bistro', 'eatery', 'kitchen', 'chef'],
	},
	{
		key: 'legal_service',
		label: 'Legal Service',
		starterPages: ['Home', 'Services', 'About', 'FAQs', 'Contact'],
		keywords: ['lawyer', 'attorney', 'law office', 'legal', 'law firm', 'firm', 'estate planning', 'family law'],
	},
	{
		key: 'financial_service',
		label: 'Financial Service',
		starterPages: ['Home', 'Services', 'About', 'Resources', 'Contact'],
		keywords: ['accountant', 'bookkeeper', 'bookkeeping', 'tax prep', 'tax preparation', 'financial advisor', 'insurance', 'wealth', 'cpa', 'payroll'],
	},
	{
		key: 'real_estate_service',
		label: 'Real Estate Service',
		starterPages: ['Home', 'Services', 'About', 'Listings', 'Contact'],
		keywords: ['realtor', 'real estate agent', 'brokerage', 'property management', 'real estate', 'listing', 'listings', 'broker'],
	},
	{
		key: 'health_service',
		label: 'Health Service',
		starterPages: ['Home', 'Services', 'About', 'FAQs', 'Contact'],
		keywords: ['doctor', 'dentist', 'clinic', 'therapy office', 'medical', 'healthcare', 'chiropractor', 'orthodontist', 'pediatrician', 'therapist'],
	},
	{
		key: 'wellness_service',
		label: 'Wellness Service',
		starterPages: ['Home', 'Services', 'About', 'Offerings', 'Contact'],
		keywords: ['massage', 'holistic care', 'meditation', 'wellness practice', 'wellness', 'reiki', 'breathwork', 'mindfulness'],
	},
	{
		key: 'beauty_service',
		label: 'Beauty Service',
		starterPages: ['Home', 'Services', 'About', 'Gallery', 'Contact'],
		keywords: ['salon', 'barber', 'spa', 'esthetician', 'nail studio', 'beauty', 'hair stylist', 'lash', 'makeup artist'],
	},
	{
		key: 'fitness_service',
		label: 'Fitness Service',
		starterPages: ['Home', 'Programs', 'About', 'Schedule', 'Contact'],
		keywords: ['gym', 'yoga', 'pilates', 'trainer', 'fitness studio', 'fitness', 'workout', 'personal training', 'crossfit'],
	},
	{
		key: 'hospitality_service',
		label: 'Hospitality Service',
		starterPages: ['Home', 'Stay', 'About', 'Gallery', 'Contact'],
		keywords: ['hotel', 'inn', 'lodge', 'bed and breakfast', 'hospitality', 'bnb', 'guest house', 'vacation rental'],
	},
	{
		key: 'professional_service',
		label: 'Professional Service',
		starterPages: ['Home', 'Services', 'About', 'Process', 'Contact'],
		keywords: ['consultant', 'consulting', 'agency', 'b2b services', 'business services', 'advisory', 'strategy', 'operations'],
	},
	{
		key: 'creative_service',
		label: 'Creative Service',
		starterPages: ['Home', 'Services', 'About', 'Work', 'Contact'],
		keywords: ['designer', 'illustrator', 'creative studio', 'artist for hire', 'creative', 'brand designer', 'copywriter'],
	},
	{
		key: 'service_portfolio',
		label: 'Service & Portfolio',
		starterPages: ['Home', 'Services', 'Portfolio', 'About', 'Contact'],
		keywords: ['photographer', 'videographer', 'architect', 'interior designer', 'tattoo artist', 'portfolio', 'studio portfolio'],
	},
	{
		key: 'event_service',
		label: 'Event Service',
		starterPages: ['Home', 'Services', 'Packages', 'Gallery', 'Contact'],
		keywords: ['event planner', 'wedding planner', 'dj', 'venue styling', 'events', 'planner', 'coordinator', 'florist'],
	},
	{
		key: 'automotive_service',
		label: 'Automotive Service',
		starterPages: ['Home', 'Services', 'About', 'FAQs', 'Contact'],
		keywords: ['auto repair', 'mechanic', 'detailing', 'tire shop', 'automotive', 'oil change', 'car wash'],
	},
	{
		key: 'pet_service',
		label: 'Pet Service',
		starterPages: ['Home', 'Services', 'About', 'FAQs', 'Contact'],
		keywords: ['dog grooming', 'pet sitting', 'boarding', 'training', 'pet service', 'dog walker', 'groomer'],
	},
	{
		key: 'education_service',
		label: 'Education Service',
		starterPages: ['Home', 'Programs', 'About', 'FAQs', 'Contact'],
		keywords: ['tutor', 'academy', 'music lessons', 'coach', 'course business', 'education', 'classes', 'lessons'],
	},
	{
		key: 'nonprofit_or_community_organization',
		label: 'Nonprofit or Community Organization',
		starterPages: ['Home', 'About', 'Programs', 'Get Involved', 'Contact'],
		keywords: ['nonprofit', 'community organization', 'foundation', 'ministry', 'charity', 'community', 'church', 'mission'],
	},
	{
		key: 'product_business',
		label: 'Product Business',
		starterPages: ['Home', 'Shop', 'About', 'FAQs', 'Contact'],
		keywords: ['shop', 'boutique', 'store', 'ecommerce brand', 'product line', 'ecommerce', 'retail', 'products'],
	},
] as const;

export type SiteProfileStarterCategoryDefinition = (typeof SITE_PROFILE_STARTER_CATEGORY_DEFINITIONS)[number];
export type SiteProfileStarterCategoryKey = SiteProfileStarterCategoryDefinition['key'];

type StarterPageTemplate = 'home' | 'content' | 'images' | 'contact';

const IMAGE_PAGE_TITLES = new Set(['Gallery', 'Listings', 'Portfolio', 'Shop', 'Stay', 'Work']);

function normalizeText(value: string): string {
	return value.trim().toLowerCase().replace(/[^a-z0-9]+/g, ' ').replace(/\s+/g, ' ');
}

export function starterTemplateForPageTitle(title: string): StarterPageTemplate {
	const normalized = title.trim();
	if (normalized === 'Home') return 'home';
	if (normalized === 'Contact') return 'contact';
	if (IMAGE_PAGE_TITLES.has(normalized)) return 'images';
	return 'content';
}

export function starterPathForPageTitle(title: string): string {
	const normalized = title.trim().toLowerCase();
	if (normalized === 'home') return '/';
	return `/${normalized.replace(/\s+/g, '-')}`;
}

export function buildStarterPageDefinitions(titles: readonly string[]): OrionDefaultPageDefinition[] {
	return titles.map((title) => ({
		title,
		path: starterPathForPageTitle(title),
		template: starterTemplateForPageTitle(title),
	}));
}

export function getStarterCategoryDefinition(
	key: string | null | undefined,
): SiteProfileStarterCategoryDefinition | null {
	if (!key) return null;
	return SITE_PROFILE_STARTER_CATEGORY_DEFINITIONS.find((definition) => definition.key === key) ?? null;
}

export function starterCategoryLabel(key: string | null | undefined): string {
	return getStarterCategoryDefinition(key)?.label ?? '';
}

export function starterPagesForCategory(key: string | null | undefined): OrionDefaultPageDefinition[] {
	const definition = getStarterCategoryDefinition(key);
	return definition ? buildStarterPageDefinitions(definition.starterPages) : [];
}

export function starterTemplatesForPages(pages: readonly OrionDefaultPageDefinition[]): string[] {
	const templates: string[] = [];
	for (const page of pages) {
		if (!templates.includes(page.template)) templates.push(page.template);
	}
	return templates;
}

export function inferStarterCategoryKey(...values: Array<string | null | undefined>): SiteProfileStarterCategoryKey | '' {
	const haystack = normalizeText(values.filter(Boolean).join(' '));
	if (!haystack) return '';

	let bestKey: SiteProfileStarterCategoryKey | '' = '';
	let bestScore = 0;

	for (const definition of SITE_PROFILE_STARTER_CATEGORY_DEFINITIONS) {
		let score = 0;
		for (const keyword of definition.keywords) {
			if (haystack.includes(normalizeText(keyword))) score += keyword.includes(' ') ? 3 : 1;
		}
		if (score > bestScore) {
			bestScore = score;
			bestKey = definition.key;
		}
	}

	return bestKey;
}
