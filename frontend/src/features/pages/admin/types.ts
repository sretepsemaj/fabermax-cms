import type { CmsPage } from '../core/types';

/** Private admin list projection, not part of visitor page data. */
export type AdminPageListItem = CmsPage & { seo_unchecked?: boolean };
