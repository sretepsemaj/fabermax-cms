// Client-side hydration for the site navigation.
// This file runs in the browser and enhances the server-rendered nav markup by
// adding mobile menu interactions only.

function initMobileMenu() {
	// Mobile menu is controlled with:
	// - #siteNavMenuBtn (hamburger button)
	// - #siteNavMenuPanel (container that becomes hidden/visible)
	// - #siteNavLinks (links inside; clicking a link closes the menu)
	const btn = document.getElementById('siteNavMenuBtn');
	const panel = document.getElementById('siteNavMenuPanel');
	const links = document.getElementById('siteNavLinks');
	if (!btn || !panel) return;

	function isOpen() {
		return btn.getAttribute('aria-expanded') === 'true';
	}

	function setOpen(nextOpen) {
		btn.setAttribute('aria-expanded', nextOpen ? 'true' : 'false');
		panel.classList.toggle('hidden', !nextOpen);
	}

	function toggle() {
		setOpen(!isOpen());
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

	// Close on Escape
	document.addEventListener('keydown', (ev) => {
		if (ev.key !== 'Escape') return;
		if (!isOpen()) return;
		setOpen(false);
		btn.focus?.();
	});

	// Close when clicking outside the nav menu (mobile only)
	document.addEventListener('click', (ev) => {
		if (!isOpen()) return;
		const t = ev.target;
		if (!(t instanceof Node)) return;
		if (btn.contains(t)) return;
		if (panel.contains(t)) return;
		setOpen(false);
	});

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

	// Enable hamburger toggle.
	initMobileMenu();
}

if (document.readyState === 'loading') {
	// Run after initial HTML is parsed.
	document.addEventListener('DOMContentLoaded', init);
} else {
	// Document is already ready (e.g. script loaded late).
	init();
}
