import type { APIRoute } from 'astro';

import { redirectWithErrorKey } from '../../../../lib/admin/actionMessages';
import { resolveApiBaseUrl, withForwardedRequestHeaders } from '../../../../lib/api';

// Arrival on a site's own address with a single-use code from the login on
// the app's address. The backend checks the code was made for this address
// and answers with a session cookie for it.
export const GET: APIRoute = async ({ url }) => {
	const code = url.searchParams.get('code') ?? '';
	const failed = new Response(null, {
		status: 303,
		headers: { Location: redirectWithErrorKey('/admin/auth', 'admin.auth.handoff_failed') },
	});
	if (!code) return failed;

	const configured = resolveApiBaseUrl(undefined).replace(/\/+$/, '');
	const base = configured.startsWith('/') ? `${url.origin}${configured}` : configured;
	const res = await fetch(`${base}/admin/v1/auth/handoff/redeem`, {
		method: 'POST',
		headers: withForwardedRequestHeaders({ 'Content-Type': 'application/json' }),
		body: JSON.stringify({ code }),
	});
	const setCookie = res.headers.get('set-cookie');
	if (!res.ok || !setCookie) return failed;

	// Leave the code out of the address bar and history.
	return new Response(null, {
		status: 303,
		headers: { Location: '/admin', 'Set-Cookie': setCookie, 'Referrer-Policy': 'no-referrer' },
	});
};
