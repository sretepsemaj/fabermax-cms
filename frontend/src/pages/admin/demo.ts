import type { APIRoute } from 'astro';

import { DEMO_COOKIE, DEMO_EMAIL_COOKIE } from '../../lib/demoLink';

export const prerender = false;

const FOURTEEN_DAYS = 14 * 24 * 60 * 60;

// The demo link (<slug>.cms.fabermax.com/admin/demo?email=…&invite_token=…):
// keeps the invite in cookies on the site's address and opens its home page.
// The backend checks the token on every read (services/sites/demo_link.py).
export const GET: APIRoute = ({ url, cookies, redirect }) => {
	const token = url.searchParams.get('invite_token')?.trim() ?? '';
	const email = url.searchParams.get('email')?.trim() ?? '';
	if (token && email) {
		const options = { path: '/', httpOnly: true, sameSite: 'lax' as const, secure: url.protocol === 'https:', maxAge: FOURTEEN_DAYS };
		cookies.set(DEMO_COOKIE, token, options);
		cookies.set(DEMO_EMAIL_COOKIE, email, options);
	}
	return redirect('/', 302);
};
