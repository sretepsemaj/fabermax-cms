import { DEFAULT_CONTENT_SECTION } from './sections';

function asInputValue(el: Element | null): string {
	if (!el) return '';
	if ('value' in el) return String((el as any).value ?? '');
	return '';
}

function getSectionLayoutVariant(sectionEl: Element): string {
	const checkedRadio = sectionEl.querySelector('input[type="radio"][name$="-layout_variant"]:checked');
	return asInputValue(checkedRadio).trim();
}

export function initContentSectionsEditor(root: ParentNode | null = document): void {
	const sectionsEditor = root?.querySelector?.('[data-content-sections-editor]') as HTMLElement | null;
	if (!sectionsEditor) return;

	const list = sectionsEditor.querySelector('[data-section-list]') as HTMLElement | null;
	const hidden = sectionsEditor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	const addButton = sectionsEditor.querySelector('[data-add-section]') as HTMLButtonElement | null;
	const template = sectionsEditor.querySelector('template[data-section-template]') as HTMLTemplateElement | null;

	if (!list || !hidden || !addButton || !template) return;

	const sync = () => {
		const sections = Array.from(list.querySelectorAll('[data-section]')).map((sectionEl) => {
			const heading = sectionEl.querySelector('[data-section-heading]');
			const body = sectionEl.querySelector('[data-section-body]');
			const image = sectionEl.querySelector('[data-section-image]');

			return {
				layout_variant: getSectionLayoutVariant(sectionEl) || DEFAULT_CONTENT_SECTION.layout_variant,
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
	};

	list.addEventListener('input', () => sync());
	list.addEventListener('click', (event) => {
		const target = event.target;
		if (!(target instanceof HTMLElement)) return;
		if (target.hasAttribute('data-remove-section')) {
			const section = target.closest('[data-section]');
			if (section) {
				section.remove();
				renumber();
				sync();
			}
		}
	});

	addButton.addEventListener('click', () => {
		const fragment = template.content.cloneNode(true) as DocumentFragment;
		list.appendChild(fragment);

		const lastSection = list.querySelector('[data-section]:last-child');
		const initPickers = (window as any).initImagePathPickers as ((root?: ParentNode | null) => void) | undefined;
		if (typeof initPickers === 'function') {
			initPickers(lastSection ?? list);
		}
		renumber();
		sync();
	});

	sectionsEditor.closest('form')?.addEventListener('submit', () => sync());
	renumber();
	sync();
}
