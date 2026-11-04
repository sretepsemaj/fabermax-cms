// On a touch screen a scroll-in photo keeps its words until it is tapped: the first
// tap on a photo shows its name and price (data-dive-named, styles/motion/dive.css),
// a second tap on the same photo opens it. A mouse, a pen hovering or the keyboard
// open it at once; their words show on pointing or focus. Where the names always
// show (a category fade, data-dive-names="always"), one tap opens.
export function initializeDiveTap(): void {
	const root = document.documentElement;
	if (root.hasAttribute('data-dive-tap')) return;
	root.setAttribute('data-dive-tap', '');
	let lastPointer = '';
	document.addEventListener('pointerdown', (event) => { lastPointer = event.pointerType; }, { capture: true, passive: true });
	document.addEventListener('click', (event) => {
		if (lastPointer !== 'touch' || event.detail === 0 || !(event.target instanceof Element)) return;
		const link = event.target.closest('a[href]');
		const stage = event.target.closest('.fm-dive-stage');
		if (!link || !stage || !(stage.contains(link) || link === stage) || !stage.querySelector('.fm-dive-caption')) return;
		if (stage.hasAttribute('data-dive-named') || stage.closest('[data-dive-names="always"]')) return;
		event.preventDefault();
		document.querySelectorAll('[data-dive-named]').forEach((named) => named.removeAttribute('data-dive-named'));
		stage.setAttribute('data-dive-named', '');
	}, { capture: true });
}
