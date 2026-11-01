// Progressive enhancement only. CSS owns the scroll-linked animation; there
// are no scroll listeners, timers, wheel handlers, scroll locks or snap points.
export function initializeScenes(): void {
	document.querySelectorAll<HTMLButtonElement>('[data-scene-toggle]:not([data-initialized])').forEach(button => {
		const root = button.closest<HTMLElement>('[data-scene-root]');
		if (!root) return;
		button.dataset.initialized = '';
		const reduced = matchMedia('(prefers-reduced-motion: reduce)');
		const supported = CSS.supports('animation-timeline', 'view()') && CSS.supports('view-timeline-name', '--fm-scene');
		let paused = false;
		const update = () => {
			const enabled = supported && !reduced.matches && document.body.dataset.siteMotion !== 'none';
			root.toggleAttribute('data-scene-ready', enabled);
			root.toggleAttribute('data-scenes-paused', paused);
			button.hidden = !enabled;
			button.textContent = `Scroll effects: ${paused ? 'off' : 'on'}`;
			button.setAttribute('aria-pressed', String(!paused));
		};
		button.addEventListener('click', () => { paused = !paused; update(); });
		reduced.addEventListener('change', update);
		const observer = new MutationObserver(update);
		observer.observe(document.body, { attributes: true, attributeFilter: ['data-site-motion'] });
		document.addEventListener('astro:before-swap', () => {
			reduced.removeEventListener('change', update);
			observer.disconnect();
		}, { once: true });
		update();
	});
}
