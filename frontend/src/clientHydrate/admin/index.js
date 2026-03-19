import { byId } from '../lib/dom.js';
import { fetchJson } from '../lib/http.js';
import { requireSession } from '../lib/auth.js';

async function logout() {
	return await fetchJson('/api/admin/auth/logout', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
	});
}

function init() {
	const logoutBtn = byId('logoutBtn');
	if (!logoutBtn) return;

	requireSession().catch(() => {});

	logoutBtn.addEventListener('click', async () => {
		logoutBtn.disabled = true;
		try {
			await logout();
		} catch {
			// ignore
		}
		logoutBtn.disabled = false;
		window.location.href = '/admin/auth';
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
