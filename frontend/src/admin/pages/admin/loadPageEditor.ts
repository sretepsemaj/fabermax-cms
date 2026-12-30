import type { AstroGlobal } from 'astro';
import {
	loadAdminPage,
	loadAdminPages,
	loadAdminPageTemplate,
	requireAdminOrRedirect,
} from './ssr';
import { loadAdminImages } from '../../media/images/admin/ssr';
import { mediaCollectionOptionsFromPages } from '../../media/core/collections';
import { loadAdminContext } from '../../../lib/admin/context';
import { resolveAdminNotice } from '../../../lib/admin/actionMessages';
import type { AdminMediaImageItem } from '../../media/core/types';
import { getAdminPageEditView } from './pageEditView';
import { menuParentChoice } from './menuParents';
import { getMySites } from '../../../lib/admin/sites';
import { apiFetch } from '../../../lib/api';
import type { SlotLayoutChoice } from '../sections/core/slotSection';

export async function loadPageEditor(Astro: AstroGlobal) {
	const redirect = await requireAdminOrRedirect(Astro);
	if (redirect) return redirect;

	const { profile: siteProfile, t, tf } = await loadAdminContext(Astro, [
		'admin/index/header',
		'admin/actions',
		'admin/pages/templates',
		'admin/media/image_picker',
		'admin/pages/edit/header',
		'admin/pages/edit/summary',
		'admin/pages/edit/settings',
		'admin/pages/edit/content',
		'admin/pages/edit/seo',
		'admin/pages/edit/actions',
		'admin/pages/edit/templates/home',
		'admin/pages/edit/templates/content',
		'admin/pages/edit/templates/contact',
		'admin/pages/edit/templates/media',
	]);

	const id = Number(String(Astro.params.id || '').trim());
	if (!Number.isFinite(id) || id <= 0) {
		return Astro.redirect('/admin/pages?error=' + encodeURIComponent(t('admin.pages.edit.header.invalid_page', 'Select a valid page to edit.')));
	}

	const { statusMessage, errorMessage } = resolveAdminNotice(Astro.url.searchParams, t);

	const images = (await loadAdminImages(Astro)) as AdminMediaImageItem[];
	const page = await loadAdminPage(Astro, id);
	const pages = await loadAdminPages(Astro);
	const collectionOptions = mediaCollectionOptionsFromPages(pages);
	const menuParents = menuParentChoice(page, pages);

	// Operators may write slot section layouts; the backend checks the same on save.
	let canEditLayouts = false;
	try {
		const current = (await getMySites({ cookie: Astro.request.headers.get('cookie') ?? '' })).find((site) => site.current);
		canEditLayouts = current?.role === 'operator';
	} catch {
		canEditLayouts = false;
	}

	// The ready-made layouts anyone may add.
	let slotLayouts: SlotLayoutChoice[] = [];
	try {
		const data = await apiFetch<{ items?: SlotLayoutChoice[] }>('/admin/v1/slot-layouts', { headers: { cookie: Astro.request.headers.get('cookie') ?? '' } });
		slotLayouts = Array.isArray(data.items) ? data.items : [];
	} catch {
		slotLayouts = [];
	}
	const templateMeta = await loadAdminPageTemplate(Astro, page.template);

	const { templateLabel, selectedContent, normalizedPath, reservedPathReason, viewHref } =
		getAdminPageEditView({
			page,
			templateMeta,
		});
	const templateValue = String(page.template || '').trim().toLowerCase();
	const localizedTemplateLabel = templateValue
		? t(`admin.pages.templates.${templateValue}.label`, templateLabel || templateValue)
		: templateLabel;

	const editorTitle = tf('admin.pages.edit.header.title', 'Edit {template} page', {
		template: localizedTemplateLabel || t('admin.pages.edit.header.fallback_template', 'page'),
	});
	return {
		t, tf, editorTitle, viewHref, page, templateMeta, localizedTemplateLabel, selectedContent,
		normalizedPath, reservedPathReason, images, collectionOptions, menuParents, canEditLayouts,
		slotLayouts, pages, siteProfile, statusMessage, errorMessage,
	};
}
