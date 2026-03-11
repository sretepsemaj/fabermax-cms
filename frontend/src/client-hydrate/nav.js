function updateNavFromSiteConfig(data) {
	const links = document.getElementById('siteNavLinks');
	if (links) {
		const items = Array.isArray(data?.navItems) ? data.navItems : [];
		const enabled = items.filter((it) => it && it.enabled !== false && typeof it.href === 'string');
		if (enabled.length) {
			links.innerHTML = '';
			for (const it of enabled) {
				const a = document.createElement('a');
				a.href = String(it.href);
				a.className = 'hover:underline';
				a.textContent = String(it.label || it.key || it.href);
				links.appendChild(a);
			}
		}
	}

	const siteNameEl = document.getElementById('siteNavName');
	if (siteNameEl && typeof data?.siteName === 'string') {
		siteNameEl.textContent = data.siteName;
	}

	const logoEl = document.getElementById('siteNavLogo');
	const logoPath = typeof data?.logoPath === 'string' ? data.logoPath.trim() : '';
	if (logoEl) {
		if (logoPath) {
			logoEl.src = logoPath;
			logoEl.style.display = '';
		} else {
			logoEl.style.display = 'none';
		}
	}
}

export async function refreshSiteNav() {
	try {
		const res = await fetch('/api/content/site', { headers: { Accept: 'application/json' } });
		if (!res.ok) return;
		const data = await res.json();
		updateNavFromSiteConfig(data);
	} catch {
		// ignore
	}
}

function init() {
	if (!document.getElementById('siteNavLinks')) return;
	refreshSiteNav();
	window.addEventListener('siteconfig:updated', (ev) => {
		try {
			const detail = ev && typeof ev === 'object' && 'detail' in ev ? ev.detail : null;
			if (detail) updateNavFromSiteConfig(detail);
			else refreshSiteNav();
		} catch {
			refreshSiteNav();
		}
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
