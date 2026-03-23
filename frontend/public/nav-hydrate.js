function byId(id) {
	return document.getElementById(id);
}

function initMobileMenu() {
	const btn = byId('siteNavMenuBtn');
	const panel = byId('siteNavMenuPanel');
	const links = byId('siteNavLinks');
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

	document.addEventListener('keydown', (ev) => {
		if (ev.key !== 'Escape') return;
		if (!isOpen()) return;
		setOpen(false);
		btn.focus?.();
	});

	document.addEventListener('click', (ev) => {
		if (!isOpen()) return;
		const t = ev.target;
		if (!(t instanceof Node)) return;
		if (btn.contains(t)) return;
		if (panel.contains(t)) return;
		setOpen(false);
	});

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
	if (!byId('siteNavLinks')) return;
	initMobileMenu();
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
