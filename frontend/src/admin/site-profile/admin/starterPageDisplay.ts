import { STARTER_PAGE_FALLBACK_LABELS, STARTER_PAGE_FALLBACK_SLUGS, starterPageLabelKey, starterPageSlugKey } from '../../orion/core/workflow/site-profile';
import type { DefaultPageDefinition, SiteProfile } from '../core/types';

export function profileTypeKey(profile: SiteProfile): string {
	const { site_profile_type_key: type, starter_category_key: legacy } = profile.metadata ?? {};
	return typeof type === 'string' && type ? type : typeof legacy === 'string' ? legacy : '';
}

export function starterTranslations(t: (key: string, fallback: string) => string) {
	const translate = (values: Record<string, string>, keyFor: (key: string) => string): Record<string, string> =>
		Object.fromEntries(Object.entries(values).map(([key, value]) => [key, t(keyFor(key), value)]));
	return {
		labels: translate(STARTER_PAGE_FALLBACK_LABELS, starterPageLabelKey),
		slugs: translate(STARTER_PAGE_FALLBACK_SLUGS, starterPageSlugKey),
		templates: translate({ home: 'HOME', content: 'CONTENT', media: 'MEDIA', contact: 'CONTACT' }, key => `admin.pages.templates.${key}.label`),
	};
}

export function localizeSuggestion(page: DefaultPageDefinition, strings: ReturnType<typeof starterTranslations>) {
	const path = page.path.trim().toLowerCase();
	const key = path === '/' ? 'home' : path.replace(/^\/+/, '').replace(/-/g, '_');
	const slug = strings.slugs[key];
	return {
		title: strings.labels[key] || page.title,
		path: key === 'home' ? '/' : slug ? `/${slug.trim().replace(/^\/+|\/+$/g, '')}` : page.path,
		template: strings.templates[page.template] || page.template,
	};
}
