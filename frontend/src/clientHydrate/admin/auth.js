import { byId } from '../lib/dom.js';
import { setStatus } from '../lib/status.js';
import { fetchJson } from '../lib/http.js';

function setUiLoggedIn({ username }) {
	const goAdmin = byId('goAdmin');
	const loginBtn = byId('loginBtn');
	const logoutBtn = byId('logoutBtn');
	const status = byId('status');

	if (goAdmin) goAdmin.style.visibility = 'visible';
	if (loginBtn) loginBtn.disabled = true;
	if (logoutBtn) {
		logoutBtn.hidden = false;
		logoutBtn.disabled = false;
	}
	if (status) status.textContent = username ? `Signed in as ${username}.` : 'Signed in.';
}

function setUiLoggedOut() {
	const goAdmin = byId('goAdmin');
	const loginBtn = byId('loginBtn');
	const logoutBtn = byId('logoutBtn');
	const status = byId('status');

	if (goAdmin) goAdmin.style.visibility = 'hidden';
	if (loginBtn) loginBtn.disabled = false;
	if (logoutBtn) {
		logoutBtn.hidden = true;
		logoutBtn.disabled = false;
	}
	if (status) status.textContent = 'Not signed in.';
}

async function loadMe() {
	const status = byId('status');
	try {
		const { res, data } = await fetchJson('/api/admin/auth/me', { method: 'GET' });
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
	return await fetchJson('/api/admin/auth/login', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ username, password }),
	});
}

async function logout() {
	return await fetchJson('/api/admin/auth/logout', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
	});
}

function init() {
	const form = byId('loginForm');
	const usernameInput = byId('username');
	const passwordInput = byId('password');
	const status = byId('status');
	const loginBtn = byId('loginBtn');
	const logoutBtn = byId('logoutBtn');

	setUiLoggedOut();
	loadMe();

	if (form) {
		form.addEventListener('submit', async (e) => {
			e.preventDefault();
			const username = String(usernameInput && usernameInput.value ? usernameInput.value : '').trim();
			const password = String(passwordInput && passwordInput.value ? passwordInput.value : '');
			if (!username || !password) return;

			if (loginBtn) loginBtn.disabled = true;
			setStatus(status, 'Signing in...');

			let res;
			try {
				({ res } = await login(username, password));
			} catch {
				res = null;
			}

			if (!res || !res.ok) {
				if (loginBtn) loginBtn.disabled = false;
				setStatus(status, res && res.status === 401 ? 'Invalid credentials.' : 'Login failed.');
				return;
			}

			if (usernameInput) usernameInput.value = '';
			if (passwordInput) passwordInput.value = '';
			setStatus(status, 'Signed in. Redirecting...');

			setTimeout(() => {
				window.location.href = '/admin';
			}, 300);
		});
	}

	if (logoutBtn) {
		logoutBtn.addEventListener('click', async () => {
			logoutBtn.disabled = true;
			setStatus(status, 'Signing out...');
			try {
				await logout();
			} catch {
				// ignore
			}
			logoutBtn.disabled = false;
			setUiLoggedOut();
			setStatus(status, 'Signed out.');
		});
	}
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
