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

function setUiLoggedIn({ username }) {
	const goAdmin = qs('goAdmin');
	const loginBtn = qs('loginBtn');
	const logoutBtn = qs('logoutBtn');
	const status = qs('status');

	if (goAdmin) goAdmin.style.visibility = 'visible';
	if (loginBtn) loginBtn.disabled = true;
	if (logoutBtn) {
		logoutBtn.hidden = false;
		logoutBtn.disabled = false;
	}
	if (status) status.textContent = username ? `Signed in as ${username}.` : 'Signed in.';
}

function setUiLoggedOut() {
	const goAdmin = qs('goAdmin');
	const loginBtn = qs('loginBtn');
	const logoutBtn = qs('logoutBtn');
	const status = qs('status');

	if (goAdmin) goAdmin.style.visibility = 'hidden';
	if (loginBtn) loginBtn.disabled = false;
	if (logoutBtn) {
		logoutBtn.hidden = true;
		logoutBtn.disabled = false;
	}
	if (status) status.textContent = 'Not signed in.';
}

async function loadMe() {
	const status = qs('status');
	try {
		const { res, data } = await apiJson('/api/admin/auth/me', { method: 'GET' });
		if (res.ok) {
			setUiLoggedIn({ username: data && typeof data.username === 'string' ? data.username : '' });
			return;
		}
		if (res.status === 401 || res.status === 403) {
			setUiLoggedOut();
			return;
		}
		setUiLoggedOut();
		if (status) status.textContent = 'Failed to check session.';
	} catch (e) {
		setUiLoggedOut();
		if (status) status.textContent = 'Failed to check session.';
	}
}

async function login(username, password) {
	return await apiJson('/api/admin/auth/login', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ username, password }),
	});
}

async function logout() {
	return await apiJson('/api/admin/auth/logout', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
	});
}

function init() {
	const form = qs('loginForm');
	const usernameInput = qs('username');
	const passwordInput = qs('password');
	const status = qs('status');
	const loginBtn = qs('loginBtn');
	const logoutBtn = qs('logoutBtn');

	setUiLoggedOut();
	loadMe();

	if (form) {
		form.addEventListener('submit', async (e) => {
			e.preventDefault();
			const username = String(usernameInput && usernameInput.value ? usernameInput.value : '').trim();
			const password = String(passwordInput && passwordInput.value ? passwordInput.value : '');
			if (!username || !password) return;

			if (loginBtn) loginBtn.disabled = true;
			if (status) status.textContent = 'Signing in...';

			let res;
			try {
				({ res } = await login(username, password));
			} catch {
				res = null;
			}

			if (!res || !res.ok) {
				if (loginBtn) loginBtn.disabled = false;
				if (status) status.textContent = res && res.status === 401 ? 'Invalid credentials.' : 'Login failed.';
				return;
			}

			if (usernameInput) usernameInput.value = '';
			if (passwordInput) passwordInput.value = '';
			if (status) status.textContent = 'Signed in. Redirecting...';

			setTimeout(() => {
				window.location.href = '/admin';
			}, 300);
		});
	}

	if (logoutBtn) {
		logoutBtn.addEventListener('click', async () => {
			logoutBtn.disabled = true;
			if (status) status.textContent = 'Signing out...';
			try {
				await logout();
			} catch {
				// ignore
			}
			logoutBtn.disabled = false;
			setUiLoggedOut();
			if (status) status.textContent = 'Signed out.';
		});
	}
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
