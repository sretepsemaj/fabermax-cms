import type { ContactLayoutVariant } from './types';

export type ContactLayoutOption = {
	value: ContactLayoutVariant;
	label: string;
	description: string;
};

export const CONTACT_LAYOUT_OPTIONS: ContactLayoutOption[] = [
	{
		value: 'stacked',
		label: 'Stacked',
		description: 'Intro first, contact details below.',
	},
	{
		value: 'split',
		label: 'Split',
		description: 'Intro and contact details side by side on wider screens.',
	},
];

export function resolveContactLayout(value: unknown): ContactLayoutVariant {
	const normalized = String(value || '').trim().toLowerCase();
	return CONTACT_LAYOUT_OPTIONS.some((option) => option.value === normalized)
		? normalized as ContactLayoutVariant
		: 'stacked';
}
