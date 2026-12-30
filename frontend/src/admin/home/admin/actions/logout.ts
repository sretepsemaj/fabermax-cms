import type { APIRoute } from 'astro';

import { redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { resolveApiBaseUrl, withForwardedRequestHeaders } from '../../../../lib/api';
import { appLoginUrl } from '../../../../lib/appAddress';

// Ends the whole sign-in: this address's session and every other one it
// came from or handed off to, in this browser. Then back to the one login
// page, on the app's own address.
export const POST: APIRoute = async ({ request, url }) => {
	const configured = resolveApiBaseUrl(undefined).replace(/\/+$/, '');
	const base = configured.startsWith('/') ? `${url.origin}${configured}` : configured;

	const headers = new Headers({ Location: appLoginUrl(url, redirectWithMessageKey('', 'admin.auth.logged_out')) });
	try {
		const res = await fetch(`${base}/admin/v1/auth/logout`, {
			method: 'POST',
			headers: withForwardedRequestHeaders({ cookie: request.headers.get('cookie') ?? '' }),
		});
		// Clears this address's cookie; the session behind it is already ended.
		const setCookie = res.headers.get('set-cookie');
		if (setCookie) headers.set('Set-Cookie', setCookie);
	} catch {
		// Still leave the admin; the login page shows whether a session remains.
	}
	return new Response(null, { status: 303, headers });
};
