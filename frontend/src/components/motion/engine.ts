// The motion engine: the Picture first skin's one curve (skins/picture-first/skin.js)
// for every scene. Each scroll scene (.fm-dive-scene, and the skin's .g-track) is a tall track whose stage holds
// the screen; p, from 0 to 1, is how far the reader has scrolled through the track, and
// the engine writes two variables on the scene from it, --pic and --words (0 to 1).
// styles/motion/dive.css turns them into the fades: the picture arrives first and leaves
// last, the words arrive once it has settled and leave first.
//
//   picture  in 0.04-0.24, whole 0.24-0.82, out 0.82-0.95
//   words    in 0.24-0.40, whole 0.40-0.66, out 0.66-0.78
//
// The first scene of a run is there when the page opens and the last one stays, so a
// run of scenes never starts or ends on an empty screen. The engine marks the page
// html[data-scenes-live]; without it (no script, the site's motion "none", a visitor
// who asks for less motion) the scenes stand one under another, still and whole.
// The Home stage (.h-stage) runs the same curve on a clock instead of the scroll.
// Plain script, no animation timelines, so it runs in every browser.

const ramp = (p: number, from: number, to: number) => Math.min(1, Math.max(0, (p - from) / (to - from)));

export type Fade = { pic: number; words: number };

export function pictureFirst(p: number): Fade {
	return {
		pic: ramp(p, 0.04, 0.24) * (1 - ramp(p, 0.82, 0.95)),
		words: ramp(p, 0.24, 0.4) * (1 - ramp(p, 0.66, 0.78)),
	};
}

/** The curve for a scene, the first of a run arriving whole and the last staying. */
export function sceneFade(p: number, first: boolean, last: boolean): Fade {
	const fade = pictureFirst(p);
	if (first && p < 0.4) return { pic: 1, words: 1 };
	if (last && p > 0.66) return { pic: 1, words: 1 };
	return fade;
}

function write(scene: HTMLElement, { pic, words }: Fade): void {
	scene.style.setProperty('--pic', pic.toFixed(3));
	scene.style.setProperty('--words', words.toFixed(3));
	scene.toggleAttribute('data-scene-away', pic === 0);
}

// The Home stage's clock: one painting every HOME_SECONDS, read from the time of day so
// every open screen shows the same painting at the same moment.
const HOME_SECONDS = 8;

function homeClock(stage: HTMLElement, still: MediaQueryList): () => void {
	const slides = Array.from(stage.querySelectorAll<HTMLElement>('.h-slide'));
	if (slides.length < 2) return () => undefined;
	stage.setAttribute('data-clock', '');
	const dots = document.createElement('div');
	dots.className = 'h-dots';
	dots.setAttribute('aria-hidden', 'true');
	dots.append(...slides.map(() => document.createElement('i')));
	stage.append(dots);
	let shown = -1;
	return () => {
		const time = Date.now() / 1000 / HOME_SECONDS;
		const index = Math.floor(time) % slides.length;
		if (index !== shown) {
			// The swap happens while both parts are faded out.
			shown = index;
			slides.forEach((slide, at) => slide.toggleAttribute('data-on', at === index));
			Array.from(dots.children).forEach((dot, at) => dot.classList.toggle('on', at === index));
		}
		write(stage, still.matches ? { pic: 1, words: 1 } : pictureFirst(time % 1));
	};
}

export function initializeMotionEngine(): void {
	const root = document.documentElement;
	if (root.hasAttribute('data-scenes-live') || document.body.dataset.siteMotion === 'none') return;
	const still = matchMedia('(prefers-reduced-motion: reduce)');
	// Scroll scenes: the scroll-in scenes and the skin's tracks (Media pieces, Content sections).
	const scenes = Array.from(document.querySelectorAll<HTMLElement>('.fm-dive-scene, .g-track'));
	const stage = document.querySelector<HTMLElement>('.h-stage');
	if ((scenes.length === 0 && !stage) || still.matches) return;
	root.setAttribute('data-scenes-live', '');

	const update = () => {
		const height = innerHeight;
		for (const scene of scenes) {
			const box = scene.getBoundingClientRect();
			if (box.bottom < -height || box.top > 2 * height) continue;
			const p = Math.min(1, Math.max(0, -box.top / Math.max(1, box.height - height)));
			write(scene, sceneFade(p, !scene.previousElementSibling, !scene.nextElementSibling));
		}
	};
	let queued = false;
	addEventListener('scroll', () => {
		if (queued) return;
		queued = true;
		requestAnimationFrame(() => {
			queued = false;
			update();
		});
	}, { passive: true });
	addEventListener('resize', update);
	// A visitor who turns on less motion gets the still page at once.
	still.addEventListener('change', () => {
		if (!still.matches) return;
		root.removeAttribute('data-scenes-live');
		scenes.forEach((scene) => write(scene, { pic: 1, words: 1 }));
	});
	update();

	if (stage) {
		const tick = homeClock(stage, still);
		const frame = () => {
			tick();
			requestAnimationFrame(frame);
		};
		frame();
	}
}
