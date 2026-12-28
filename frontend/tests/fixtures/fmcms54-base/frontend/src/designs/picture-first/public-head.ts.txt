import type { SiteConfig } from '../../features/siteConfig/core/types.ts';
import type { CmsPage } from '../../features/pages/core/types.ts';
import type { MediaPublicItem } from '../../features/media/core/types.ts';
import { siteName } from './parts/header/index.ts';
import type { PageHead } from './templates/page-head.ts';

const words = (value?: string | null) => (value ?? '').replace(/\s+/g, ' ').trim();
const cut = (value: string, limit: number) => {
  let result = '';
  for (const word of words(value).split(' ')) {
    const next = result ? `${result} ${word}` : word;
    if (next.length > limit) break;
    result = next;
  }
  return result.replace(/[\s,|—–:;\/\-]+$/, '');
};

/** The actual published back page, never a slug, heading or menu label. */
export function pictureGalleryTitle(pages: CmsPage[], picture?: MediaPublicItem | null): string | undefined {
  if (!picture) return undefined;
  const published = pages.filter(page => page.published && page.template === 'media');
  return (published.find(page => page.path === `/${picture.collection}/${picture.category}`)
    ?? published.find(page => page.path === `/${picture.collection}`))?.title;
}

export function publicPageHead({ site, page, picture, galleryTitle, canonical }: {
  site: SiteConfig; page?: CmsPage | null; picture?: MediaPublicItem | null; galleryTitle?: string; canonical: string;
}): PageHead {
  if (picture) {
    const material = picture.materials?.map(value => words(value)).find(Boolean) ?? '';
    const name = words(siteName(site)), size = words(picture.size), gallery = words(galleryTitle);
    const title = cut(`${words(picture.title)}${material ? `, ${material.toLowerCase()}` : ''}${name ? ` by ${name}` : ''}`, 60);
    let facts = [material, size, gallery ? `from the ${gallery}` : ''].filter(Boolean).join(', ');
    if (name) facts += `${facts ? ' ' : ''}by ${name}`;
    if (facts) facts = facts[0].toUpperCase() + facts.slice(1) + '.';
    const description = cut(words(picture.description) || facts, 160);
    return { title, lang: 'en', description, canonical, ogTitle: title, ogDescription: description, ogUrl: canonical };
  }
  const description = page?.seo_description || site.seo_defaults?.description || '';
  const ogTitle = page?.seo_title || site.seo_defaults?.title || page?.title || siteName(site);
  return { lang: 'en', description, canonical, ogTitle, ogDescription: description, ogUrl: canonical };
}
