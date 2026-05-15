import type { ContactSectionLayout } from './schema/types';

export const CONTACT_LAYOUT_VALUES = ['left', 'center', 'right'] as const satisfies readonly ContactSectionLayout[];

export const CONTACT_SECTION_LAYOUT_OPTIONS: { value: ContactSectionLayout; label: string; description: string }[] = [
	{ value: 'left', label: 'Left', description: 'Contact details align to the left.' },
	{ value: 'center', label: 'Center', description: 'Contact details sit centered on the page.' },
	{ value: 'right', label: 'Right', description: 'Contact details align to the right.' },
];

export function isContactLayout(value: unknown): value is ContactSectionLayout {
	return typeof value === 'string' && CONTACT_LAYOUT_VALUES.includes(value as ContactSectionLayout);
}

export function resolveContactLayout(value: unknown): ContactSectionLayout {
	return isContactLayout(value) ? value : 'center';
}
