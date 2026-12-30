import type { APIRoute } from 'astro';

import { redirectWithErrorKey, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { setSiteStage } from '../../../../lib/admin/sites';

// From the site list, FaberMax only: mark a site as a customer, a demo or said no.
export const POST: APIRoute = async ({ request }) => {
	const form = await request.formData();
	const siteSlug = String(form.get('site_slug') || '').trim();
	const stage = String(form.get('stage') || '').trim();

	let location = redirectWithMessageKey('/admin/sites', 'admin.auth.stage_saved');
	try {
		await setSiteStage(siteSlug, stage, { cookie: request.headers.get('cookie') ?? '' });
	} catch {
		location = redirectWithErrorKey('/admin/sites', 'admin.auth.stage_failed');
	}
	return new Response(null, { status: 303, headers: { Location: location } });
};
