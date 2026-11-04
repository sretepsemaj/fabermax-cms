// While a scroll-in scene (fm-dive, or the skin's g-track scenes) fills the screen and the visitor scrolls on into
// it, the site's sticky header steps back out of the way (html[data-header-back],
// styles/motion/steps-back.css), so the scene has the whole screen; scrolling back up,
// or leaving the scenes, brings it straight back. It stays while the header holds the
// keyboard's focus or its menu is open, for the site's motion "none", for visitors who
// ask for less motion, and where scenes do not hold the screen (the motion engine is not
// running them).
export function initializeHeaderStepsBack(): void {
	const root = document.documentElement;
	const header = document.querySelector<HTMLElement>('.header-nav-root.sticky');
	// Runs of scenes: scroll-in scenes (fm-dive), and the skin's store pieces and Content sections.
	const scenes = Array.from(document.querySelectorAll<HTMLElement>('.fm-dive, .g-scenes, .c-list'));
	if (!header || scenes.length === 0 || root.hasAttribute('data-header-steps')) return;
	if (document.body.dataset.siteMotion === 'none') return;
	const still = matchMedia('(prefers-reduced-motion: reduce)');
	root.setAttribute('data-header-steps', '');

	const inScene = () => scenes.some((scene) => {
		const box = scene.getBoundingClientRect();
		return box.top <= 0 && box.bottom >= innerHeight;
	});
	const held = () => header.matches(':focus-within') || Boolean(header.querySelector('[aria-expanded="true"]'));
	let lastY = scrollY;
	let queued = false;
	const update = () => {
		queued = false;
		const y = scrollY;
		// Scenes hold the screen only while the motion engine runs them (html[data-scenes-live]).
		const live = root.hasAttribute('data-scenes-live');
		const back = live && !still.matches && !held() && inScene() && (y > lastY + 2 || (root.hasAttribute('data-header-back') && y >= lastY - 2));
		root.toggleAttribute('data-header-back', back);
		lastY = y;
	};
	addEventListener('scroll', () => {
		if (queued) return;
		queued = true;
		requestAnimationFrame(update);
	}, { passive: true });
	header.addEventListener('focusin', () => root.removeAttribute('data-header-back'));
}
