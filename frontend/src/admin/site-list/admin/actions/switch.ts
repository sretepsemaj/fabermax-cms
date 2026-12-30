import type { APIRoute } from 'astro';

import { redirectWithErrorKey } from '../../../../lib/admin/actionMessages';
import { startHandoff } from '../../../../lib/admin/sites';

// From the site list: move to the chosen site's own address, logged in.
export const POST: APIRoute = async ({ request }) => {
	const form = await request.formData();
	const siteSlug = String(form.get('site_slug') || '').trim();

	try {
		const location = await startHandoff(siteSlug, { cookie: request.headers.get('cookie') ?? '' });
		return new Response(null, { status: 303, headers: { Location: location } });
	} catch {
		return new Response(null, {
			status: 303,
			headers: { Location: redirectWithErrorKey('/admin/sites', 'admin.auth.failed') },
		});
	}
};
