import type { AstroGlobal } from 'astro';
import { resolveAdminNotice } from '../../../lib/admin/actionMessages';
import { loadAdminContext } from '../../../lib/admin/context';
import { createDemoLink, getMySites, type AdminSite, type DemoLink } from '../../../lib/admin/sites';
import type { ApiError } from '../../../lib/types';

export async function loadSiteList(Astro: AstroGlobal) {
	// After login, for someone with more than one site, and for operators: pick
	// the site to work on. Each opens on its own address.

	const cookie = Astro.request.headers.get('cookie') ?? '';

	// "Make link" posts here, so the new link is shown once without going in an address.
	let demoLink: DemoLink | null = null;
	let demoLinkFailed = false;
	if (Astro.request.method === 'POST') {
		const form = await Astro.request.formData();
		if (form.get('form') === 'demo_link') {
			try {
				demoLink = await createDemoLink(String(form.get('site_slug') || ''), String(form.get('email') || '').trim(), { cookie });
			} catch {
				demoLinkFailed = true;
			}
		}
	}

	let sites: AdminSite[] = [];
	try {
		sites = await getMySites({ cookie });
	} catch (error) {
		if ((error as ApiError)?.status === 401) return Astro.redirect('/admin/auth');
		throw error;
	}

	const { t } = await loadAdminContext(Astro, ['admin/index/header', 'admin/auth']);
	const { statusMessage, errorMessage } = resolveAdminNotice(Astro.url.searchParams, t);
	const roleLabel = (role: string) => t(`admin.auth.role.${role}`, role);
	const stageLabel = (stage: string) => t(`admin.auth.stage.${stage}`, stage);
	// Only FaberMax (operators) sees every site, and sets each one's stage.
	const isOperator = sites.some((site) => site.role === 'operator');
	return { t, statusMessage, errorMessage, demoLink, demoLinkFailed, sites, roleLabel, stageLabel, isOperator };
}
