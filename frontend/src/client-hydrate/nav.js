// Client-side hydration for the site navigation.
// This file runs in the browser and enhances the server-rendered nav markup by:
// - Fetching latest site config (name/logo/nav links) from /api/content/site
// - Updating specific DOM elements by id (see src/components/nav.astro)
// - Handling the mobile hamburger menu toggle

function updateNavFromSiteConfig(data) {
	// 1) Update the nav links list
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

	// 2) Update the visible site name text
	const siteNameEl = document.getElementById('siteNavName');
	if (siteNameEl && typeof data?.siteName === 'string') {
		siteNameEl.textContent = data.siteName;
	}

	// 3) Update the logo image (or hide it when missing)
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
	// Fetch the canonical nav source of truth from the API.
	try {
		const res = await fetch('/api/content/site', { headers: { Accept: 'application/json' } });
		if (!res.ok) return;
		const data = await res.json();
		updateNavFromSiteConfig(data);
	} catch {
		// ignore
	}
}

function initMobileMenu() {
	// Mobile menu is controlled with:
	// - #siteNavMenuBtn (hamburger button)
	// - #siteNavMenuPanel (container that becomes hidden/visible)
	// - #siteNavLinks (links inside; clicking a link closes the menu)
	const btn = document.getElementById('siteNavMenuBtn');
	const panel = document.getElementById('siteNavMenuPanel');
	const links = document.getElementById('siteNavLinks');
	if (!btn || !panel) return;

	function setOpen(nextOpen) {
		btn.setAttribute('aria-expanded', nextOpen ? 'true' : 'false');
		panel.classList.toggle('hidden', !nextOpen);
	}

	function toggle() {
		const isOpen = btn.getAttribute('aria-expanded') === 'true';
		setOpen(!isOpen);
	}

	btn.addEventListener('click', toggle);

	if (links) {
		links.addEventListener('click', (ev) => {
			const target = ev.target;
			if (target && target.closest && target.closest('a')) {
				setOpen(false);
			}
		});
	}

	// Keep behavior consistent with the Tailwind `md:` breakpoint (768px+).
	// - Desktop: menu is open (panel visible)
	// - Mobile: menu starts closed (panel hidden until hamburger click)
	const mql = window.matchMedia('(min-width: 768px)');
	const handleBreakpoint = () => {
		if (mql.matches) setOpen(true);
		else setOpen(false);
	};

	if (typeof mql.addEventListener === 'function') mql.addEventListener('change', handleBreakpoint);
	else if (typeof mql.addListener === 'function') mql.addListener(handleBreakpoint);

	handleBreakpoint();
}

function init() {
	// If the nav isn't on the page, do nothing.
	if (!document.getElementById('siteNavLinks')) return;

	// Initial sync from API (keeps nav correct even when content changes server-side).
	refreshSiteNav();

	// Enable hamburger toggle.
	initMobileMenu();

	// When the admin "Site Settings" saves, it dispatches `siteconfig:updated`.
	// We update immediately using the event payload when available, otherwise re-fetch.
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
	// Run after initial HTML is parsed.
	document.addEventListener('DOMContentLoaded', init);
} else {
	// Document is already ready (e.g. script loaded late).
	init();
}
