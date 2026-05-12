import { DEFAULT_CONTENT_SECTION } from './sections';

function asInputValue(el: Element | null): string {
	if (!el) return '';
	if ('value' in el) return String((el as any).value ?? '');
	return '';
}

function getSectionLayoutVariant(sectionEl: Element, index: number, layoutList: HTMLElement | null): string {
	const layoutEl = layoutList?.querySelectorAll('[data-section-layout]')[index] ?? null;
	const checkedRadio =
		layoutEl?.querySelector('input[type="radio"][name$="-layout_variant"]:checked') ??
		sectionEl.querySelector('input[type="radio"][name$="-layout_variant"]:checked');
	return asInputValue(checkedRadio).trim();
}

export function initContentSectionsEditor(root: ParentNode | null = document): void {
	const sectionsEditor = root?.querySelector?.('[data-content-sections-editor]') as HTMLElement | null;
	if (!sectionsEditor) return;

	const list = sectionsEditor.querySelector('[data-section-list]') as HTMLElement | null;
	const hidden = sectionsEditor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	const addButton = sectionsEditor.querySelector('[data-add-section]') as HTMLButtonElement | null;
	const template = sectionsEditor.querySelector('template[data-section-template]') as HTMLTemplateElement | null;
	const form = sectionsEditor.closest('form');
	const layoutList = form?.querySelector('[data-section-layout-list]') as HTMLElement | null;
	const layoutTemplate = form?.querySelector('template[data-section-layout-template]') as HTMLTemplateElement | null;

	if (!list || !hidden || !addButton || !template) return;

	const sync = () => {
		const sections = Array.from(list.querySelectorAll('[data-section]')).map((sectionEl, index) => {
			const heading = sectionEl.querySelector('[data-section-heading]');
			const body = sectionEl.querySelector('[data-section-body]');
			const image = sectionEl.querySelector('[data-section-image]');

			return {
				layout_variant: getSectionLayoutVariant(sectionEl, index, layoutList) || DEFAULT_CONTENT_SECTION.layout_variant,
				heading: asInputValue(heading),
				body: asInputValue(body),
				image_path: asInputValue(image),
			};
		});

		hidden.value = JSON.stringify({ sections }, null, 2);
	};

	const renumber = () => {
		Array.from(list.querySelectorAll('[data-section]')).forEach((sectionEl, index) => {
			const title = sectionEl.querySelector('[data-section-title]');
			if (title) title.textContent = `Section ${index + 1}`;

			const imagePathInput = sectionEl.querySelector('[data-section-image]');
			if (imagePathInput instanceof HTMLInputElement) {
				imagePathInput.name = `content-section-${index}-image_path`;
			}

			Array.from(sectionEl.querySelectorAll('input[type="radio"][name$="-layout_variant"]')).forEach(
				(inputEl) => {
					if (!(inputEl instanceof HTMLInputElement)) return;
					inputEl.name = `content-section-${index}-layout_variant`;
				},
			);
		});

		Array.from(layoutList?.querySelectorAll('[data-section-layout]') ?? []).forEach((layoutEl, index) => {
			const label = layoutEl.querySelector('[data-section-layout-label]');
			if (label) label.textContent = `Section ${index + 1} layout`;

			Array.from(layoutEl.querySelectorAll('input[type="radio"][name$="-layout_variant"]')).forEach(
				(inputEl) => {
					if (!(inputEl instanceof HTMLInputElement)) return;
					inputEl.name = `content-section-${index}-layout_variant`;
				},
			);
		});
	};

	list.addEventListener('input', () => sync());
	layoutList?.addEventListener('input', () => sync());
	layoutList?.addEventListener('change', () => sync());
	list.addEventListener('click', (event) => {
		const target = event.target;
		if (!(target instanceof HTMLElement)) return;
		if (target.hasAttribute('data-remove-section')) {
			const section = target.closest('[data-section]');
			if (section) {
				const index = Array.from(list.querySelectorAll('[data-section]')).indexOf(section);
				section.remove();
				const layout = layoutList?.querySelectorAll('[data-section-layout]')[index];
				layout?.remove();
				renumber();
				sync();
			}
		}
	});

	addButton.addEventListener('click', () => {
		const fragment = template.content.cloneNode(true) as DocumentFragment;
		list.appendChild(fragment);
		if (layoutList && layoutTemplate) {
			layoutList.appendChild(layoutTemplate.content.cloneNode(true));
		}

		const lastSection = list.querySelector('[data-section]:last-child');
		const initPickers = (window as any).initImagePathPickers as ((root?: ParentNode | null) => void) | undefined;
		if (typeof initPickers === 'function') {
			initPickers(lastSection ?? list);
		}
		renumber();
		sync();
	});

	form?.addEventListener('submit', () => sync());
	renumber();
	sync();
}
