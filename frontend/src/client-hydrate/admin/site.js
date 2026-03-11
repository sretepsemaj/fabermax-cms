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
	try {
		const { res } = await apiJson('/api/admin/auth/me', { method: 'GET' });
		if (res.ok) return true;
		if (res.status === 401 || res.status === 403) {
			window.location.href = '/admin/auth';
			return false;
		}
		return true;
	} catch {
		window.location.href = '/admin/auth';
		return false;
	}
}

async function getSite() {
	const { res, data } = await apiJson('/api/content/site', { method: 'GET' });
	if (!res.ok) {
		const err = new Error('Failed to load site config');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

async function saveSite(payload) {
	const { res, data } = await apiJson('/api/content/site', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload),
	});
	if (!res.ok) {
		const err = new Error('Failed to save');
		err.status = res.status;
		err.detail = data;
		throw err;
	}
	return data;
}

function elById(id) {
	return document.getElementById(id);
}

function setNavRow(key, enabled, label) {
	const enabledEl = elById(`nav_${key}_enabled`);
	const labelEl = elById(`nav_${key}_label`);
	if (enabledEl) enabledEl.checked = Boolean(enabled);
	if (labelEl) labelEl.value = String(label || '').trim();
}

function getNavRow(key) {
	const enabledEl = elById(`nav_${key}_enabled`);
	const labelEl = elById(`nav_${key}_label`);
	return {
		enabled: Boolean(enabledEl && enabledEl.checked),
		label: String(labelEl ? labelEl.value : '').trim(),
	};
}

function init() {
	const form = document.getElementById('siteForm');
	const status = document.getElementById('status');
	const siteName = document.getElementById('siteName');
	const logoPath = document.getElementById('logoPath');

	if (!form || !status || !siteName || !logoPath) return;

	const NAV = [
		{ key: 'home', href: '/' },
		{ key: 'story', href: '/story' },
		{ key: 'photos', href: '/photos' },
		{ key: 'about', href: '/about' },
		{ key: 'contact', href: '/contact' },
	];

	async function load() {
		status.textContent = 'Loading...';
		let data;
		try {
			data = await getSite();
		} catch (e) {
			if (e && typeof e === 'object' && 'status' in e) {
				status.textContent = `Failed to load (${e.status}).`;
			} else {
				status.textContent = 'Failed to load (network error).';
			}
			return;
		}

		siteName.value = data?.siteName || '';
		logoPath.value = data?.logoPath || '';

		const map = new Map();
		if (Array.isArray(data?.navItems)) {
			for (const it of data.navItems) {
				if (!it || !it.key) continue;
				map.set(String(it.key), it);
			}
		}

		for (const def of NAV) {
			const it = map.get(def.key);
			setNavRow(def.key, it ? it.enabled !== false : true, it ? it.label : '');
		}

		status.textContent = '';
	}

	form.addEventListener('submit', async (e) => {
		e.preventDefault();
		if (!(await requireSession())) return;
		status.textContent = 'Saving...';

		const navItems = [];
		for (const def of NAV) {
			const row = getNavRow(def.key);
			navItems.push({
				key: def.key,
				href: def.href,
				enabled: row.enabled,
				label: row.label || def.key,
			});
		}

		const payload = {
			siteName: String(siteName.value || '').trim(),
			logoPath: String(logoPath.value || '').trim(),
			navItems,
		};

		try {
			await saveSite(payload);
		} catch (e2) {
			if (e2 && typeof e2 === 'object' && 'status' in e2 && e2.status === 401) {
				window.location.href = '/admin/auth';
				return;
			}
			status.textContent = 'Save failed.';
			return;
		}

		try {
			window.dispatchEvent(new CustomEvent('siteconfig:updated', { detail: payload }));
		} catch {
			// ignore
		}

		status.textContent = 'Saved.';
		setTimeout(() => (status.textContent = ''), 1500);
	});

	requireSession().then((ok) => {
		if (ok) load();
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
