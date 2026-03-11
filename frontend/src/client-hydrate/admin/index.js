function qs(id) {
	return document.getElementById(id);
}

async function apiJson(path, options = {}) {
	const res = await fetch(path, {
		...options,
		credentials: 'include',
		headers: {
			Accept: 'application/json',
			...(options.headers || {}),
		},
	});
	let data = null;
	try {
		data = await res.json();
	} catch {
		data = null;
	}
	return { res, data };
}

async function requireSession() {
	const { res } = await apiJson('/api/admin/auth/me', { method: 'GET' });
	if (res.ok) return true;
	if (res.status === 401 || res.status === 403) {
		window.location.href = '/admin/auth';
		return false;
	}
	return true;
}

async function logout() {
	return await apiJson('/api/admin/auth/logout', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
	});
}

function init() {
	const logoutBtn = qs('logoutBtn');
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
