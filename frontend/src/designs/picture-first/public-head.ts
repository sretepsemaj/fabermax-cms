import type { SiteConfig } from '../../features/siteConfig/core/types.ts';
import type { CmsPage } from '../../features/pages/core/types.ts';
import type { MediaPublicItem } from '../../features/media/core/types.ts';
import type { PageHead } from './templates/page-head.ts';

export function publicPageHead({ site, page, picture, canonical }: {
  site: SiteConfig; page?: CmsPage | null; picture?: MediaPublicItem | null; canonical: string;
}): PageHead {
  const description = picture ? picture.description || picture.title : page?.seo_description || site.seo_defaults?.description || '';
  const ogTitle = picture ? `${picture.title} — ${site.identity.site_name}` : page?.seo_title || site.seo_defaults?.title || page?.title || site.identity.site_name;
  return { lang: 'en', description, canonical, ogTitle, ogDescription: description, ogUrl: canonical };
}
