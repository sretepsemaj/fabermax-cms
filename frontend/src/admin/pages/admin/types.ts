import type { CmsPage } from '../core/types';

/** Private admin list/detail projection, not part of visitor page data. */
export type AdminPage = CmsPage & { seo_unchecked?: boolean };
export type AdminPageListItem = AdminPage;
